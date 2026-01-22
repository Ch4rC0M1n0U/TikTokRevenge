"""
Modèles de base de données
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, JSON, ForeignKey, BigInteger, Index
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from datetime import datetime

from app.database import Base


class TikTokAccount(Base):
    """Compte TikTok surveillé"""
    __tablename__ = "tiktok_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(255), unique=True, nullable=False, index=True)
    display_name = Column(String(255))
    user_id = Column(String(255), index=True)
    avatar_url = Column(Text)
    is_monitored = Column(Boolean, default=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # Relations
    live_sessions = relationship("LiveSession", back_populates="account")
    
    def __repr__(self):
        return f"<TikTokAccount {self.username}>"


class LiveSession(Base):
    """Session de live TikTok"""
    __tablename__ = "live_sessions"
    
    id = Column(Integer, primary_key=True, index=True)
    account_id = Column(Integer, ForeignKey("tiktok_accounts.id"), nullable=False, index=True)
    room_id = Column(String(255), index=True)
    title = Column(Text)
    started_at = Column(DateTime(timezone=True), nullable=False, index=True)
    ended_at = Column(DateTime(timezone=True), index=True)
    is_recording = Column(Boolean, default=False, index=True)
    viewer_count_peak = Column(Integer, default=0)
    viewer_count_current = Column(Integer, default=0)
    like_count = Column(BigInteger, default=0)
    total_messages = Column(Integer, default=0)
    recording_status = Column(String(50), default="pending")  # pending, recording, completed, error
    extra_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relations
    account = relationship("TikTokAccount", back_populates="live_sessions")
    messages = relationship("ChatMessage", back_populates="live_session", cascade="all, delete-orphan")
    events = relationship("LiveEvent", back_populates="live_session", cascade="all, delete-orphan")
    recordings = relationship("Recording", back_populates="live_session", cascade="all, delete-orphan")
    
    # Index composé pour les recherches
    __table_args__ = (
        Index('idx_account_started', 'account_id', 'started_at'),
        Index('idx_recording_status', 'is_recording', 'recording_status'),
    )
    
    def __repr__(self):
        return f"<LiveSession {self.id} - {self.account.username if self.account else 'N/A'}>"


class ChatMessage(Base):
    """Message de chat durant un live"""
    __tablename__ = "chat_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    live_session_id = Column(Integer, ForeignKey("live_sessions.id"), nullable=False, index=True)
    message_id = Column(String(255), index=True)
    username = Column(String(255), index=True)
    user_id = Column(String(255), index=True)
    message = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    extra_data = Column(JSON)  # badges, avatar, etc.
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relations
    live_session = relationship("LiveSession", back_populates="messages")
    
    # Index pour recherche full-text
    __table_args__ = (
        Index('idx_session_timestamp', 'live_session_id', 'timestamp'),
        Index('idx_username_search', 'username'),
    )
    
    def __repr__(self):
        return f"<ChatMessage {self.id} by {self.username}>"


class LiveEvent(Base):
    """Événements durant un live (gifts, joins, shares, etc.)"""
    __tablename__ = "live_events"
    
    id = Column(Integer, primary_key=True, index=True)
    live_session_id = Column(Integer, ForeignKey("live_sessions.id"), nullable=False, index=True)
    event_type = Column(String(50), nullable=False, index=True)  # gift, join, share, like, follow
    username = Column(String(255), index=True)
    user_id = Column(String(255))
    timestamp = Column(DateTime(timezone=True), nullable=False, index=True)
    data = Column(JSON)  # Détails spécifiques à l'événement
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relations
    live_session = relationship("LiveSession", back_populates="events")
    
    __table_args__ = (
        Index('idx_session_event_timestamp', 'live_session_id', 'event_type', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<LiveEvent {self.event_type} by {self.username}>"


class Recording(Base):
    """Enregistrement vidéo d'un live"""
    __tablename__ = "recordings"
    
    id = Column(Integer, primary_key=True, index=True)
    live_session_id = Column(Integer, ForeignKey("live_sessions.id"), nullable=False, index=True)
    filename = Column(String(255), nullable=False)
    filepath = Column(Text, nullable=False)
    file_size = Column(BigInteger)  # en bytes
    duration = Column(Integer)  # en secondes
    started_at = Column(DateTime(timezone=True), nullable=False)
    ended_at = Column(DateTime(timezone=True))
    status = Column(String(50), default="recording")  # recording, completed, error
    format = Column(String(20), default="mp4")
    resolution = Column(String(20))
    bitrate = Column(Integer)
    extra_data = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # Relations
    live_session = relationship("LiveSession", back_populates="recordings")
    
    def __repr__(self):
        return f"<Recording {self.filename}>"


class Export(Base):
    """Export de données"""
    __tablename__ = "exports"
    
    id = Column(Integer, primary_key=True, index=True)
    export_type = Column(String(50), nullable=False)  # full, session, account, date_range
    filename = Column(String(255), nullable=False)
    filepath = Column(Text, nullable=False)
    file_size = Column(BigInteger)
    format = Column(String(20), default="json")  # json, csv, xlsx
    parameters = Column(JSON)  # Paramètres de l'export
    status = Column(String(50), default="pending")  # pending, processing, completed, error
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    completed_at = Column(DateTime(timezone=True))
    
    def __repr__(self):
        return f"<Export {self.filename}>"
