"""
TikTok OSINT - Application principale
"""
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging
from typing import List

from app.config import settings
from app.database import engine, Base, get_db
from app.routers import lives, recordings, search, exports
from app.services.websocket_manager import manager
from app.services.monitor_manager import monitor_manager

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Lifecycle de l'application"""
    # Startup
    logger.info("🚀 Démarrage de TikTok OSINT")
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    logger.info("✅ Base de données initialisée")
    
    yield
    
    # Shutdown
    logger.info("🛑 Arrêt de TikTok OSINT")
    await monitor_manager.stop_all_monitors()
    await engine.dispose()


app = FastAPI(
    title="TikTok OSINT",
    description="Système de surveillance et d'enregistrement des lives TikTok",
    version="1.0.0",
    lifespan=lifespan
)

# Configuration CORS (uniquement Tailscale)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        f"http://{settings.TAILSCALE_IP}:{settings.FRONTEND_PORT}",
        f"http://localhost:{settings.FRONTEND_PORT}"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclusion des routers
app.include_router(lives.router, prefix="/api/lives", tags=["Lives"])
app.include_router(recordings.router, prefix="/api/recordings", tags=["Recordings"])
app.include_router(search.router, prefix="/api/search", tags=["Search"])
app.include_router(exports.router, prefix="/api/exports", tags=["Exports"])


@app.get("/")
async def root():
    """Page d'accueil de l'API"""
    return {
        "message": "TikTok OSINT API",
        "version": "1.0.0",
        "status": "running"
    }


@app.get("/health")
async def health_check():
    """Vérification de santé"""
    return {
        "status": "healthy",
        "active_monitors": len(monitor_manager.monitors),
        "websocket_connections": len(manager.active_connections)
    }


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket pour les mises à jour en temps réel"""
    await manager.connect(websocket)
    try:
        while True:
            # Garde la connexion ouverte et reçoit les messages clients
            data = await websocket.receive_text()
            logger.debug(f"Message WebSocket reçu: {data}")
    except WebSocketDisconnect:
        manager.disconnect(websocket)
        logger.info("Client WebSocket déconnecté")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=settings.BACKEND_PORT,
        reload=settings.DEBUG,
        log_level="info"
    )
