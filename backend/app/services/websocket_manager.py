"""
Gestionnaire WebSocket pour les mises à jour en temps réel
"""
from fastapi import WebSocket
from typing import List, Dict, Any
import json
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class WebSocketManager:
    """Gestionnaire des connexions WebSocket"""
    
    def __init__(self):
        self.active_connections: List[WebSocket] = []
    
    async def connect(self, websocket: WebSocket):
        """Accepte une nouvelle connexion"""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"Nouvelle connexion WebSocket. Total: {len(self.active_connections)}")
        
        # Envoie un message de bienvenue
        await self.send_personal_message({
            "type": "connection",
            "status": "connected",
            "timestamp": datetime.utcnow().isoformat()
        }, websocket)
    
    def disconnect(self, websocket: WebSocket):
        """Retire une connexion"""
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info(f"Connexion WebSocket fermée. Total: {len(self.active_connections)}")
    
    async def send_personal_message(self, message: Dict[Any, Any], websocket: WebSocket):
        """Envoie un message à une connexion spécifique"""
        try:
            await websocket.send_text(json.dumps(message))
        except Exception as e:
            logger.error(f"Erreur lors de l'envoi de message WebSocket: {e}")
            self.disconnect(websocket)
    
    async def broadcast(self, message: Dict[Any, Any]):
        """Diffuse un message à tous les clients connectés"""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_text(json.dumps(message))
            except Exception as e:
                logger.error(f"Erreur lors de la diffusion WebSocket: {e}")
                disconnected.append(connection)
        
        # Nettoie les connexions mortes
        for connection in disconnected:
            self.disconnect(connection)
    
    async def broadcast_live_start(self, live_data: Dict[Any, Any]):
        """Diffuse le démarrage d'un live"""
        await self.broadcast({
            "type": "live_start",
            "data": live_data,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def broadcast_live_end(self, live_data: Dict[Any, Any]):
        """Diffuse la fin d'un live"""
        await self.broadcast({
            "type": "live_end",
            "data": live_data,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def broadcast_chat_message(self, message_data: Dict[Any, Any]):
        """Diffuse un nouveau message de chat"""
        await self.broadcast({
            "type": "chat_message",
            "data": message_data,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def broadcast_live_event(self, event_data: Dict[Any, Any]):
        """Diffuse un événement de live"""
        await self.broadcast({
            "type": "live_event",
            "data": event_data,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def broadcast_stats_update(self, stats_data: Dict[Any, Any]):
        """Diffuse une mise à jour des statistiques"""
        await self.broadcast({
            "type": "stats_update",
            "data": stats_data,
            "timestamp": datetime.utcnow().isoformat()
        })
    
    async def broadcast_viewer_update(self, viewer_data: Dict[Any, Any]):
        """Diffuse une mise à jour du nombre de spectateurs"""
        await self.broadcast({
            "type": "viewer_update",
            "data": viewer_data,
            "timestamp": datetime.utcnow().isoformat()
        })


# Instance globale
manager = WebSocketManager()
