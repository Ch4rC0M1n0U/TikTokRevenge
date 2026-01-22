"""
Gestionnaire des moniteurs TikTok
"""
import asyncio
import logging
from typing import Dict, Optional
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.tiktok_monitor import TikTokMonitor
from app.database import AsyncSessionLocal
from app.config import settings

logger = logging.getLogger(__name__)


class MonitorManager:
    """Gestionnaire central des moniteurs TikTok"""
    
    def __init__(self):
        self.monitors: Dict[str, TikTokMonitor] = {}
        self.tasks: Dict[str, asyncio.Task] = {}
    
    async def start_monitor(self, username: str) -> bool:
        """Démarre la surveillance d'un compte"""
        if username in self.monitors:
            logger.warning(f"⚠️ Surveillance déjà active pour @{username}")
            return False
        
        if len(self.monitors) >= settings.MAX_CONCURRENT_MONITORS:
            logger.error(f"❌ Limite de {settings.MAX_CONCURRENT_MONITORS} moniteurs atteinte")
            return False
        
        try:
            # Crée une nouvelle session DB pour ce moniteur
            async with AsyncSessionLocal() as session:
                monitor = TikTokMonitor(username, session)
                self.monitors[username] = monitor
                
                # Lance le moniteur dans une tâche
                task = asyncio.create_task(self._run_monitor(username))
                self.tasks[username] = task
                
                logger.info(f"✅ Surveillance démarrée pour @{username}")
                return True
                
        except Exception as e:
            logger.error(f"❌ Erreur lors du démarrage de la surveillance pour @{username}: {e}")
            if username in self.monitors:
                del self.monitors[username]
            return False
    
    async def _run_monitor(self, username: str):
        """Exécute un moniteur"""
        monitor = self.monitors.get(username)
        if not monitor:
            return
        
        try:
            # Créé une session DB dédiée pour ce moniteur
            async with AsyncSessionLocal() as session:
                # Remplace la session
                monitor.db = session
                await monitor.start()
                
                # Garde le moniteur actif
                while monitor.is_running:
                    await asyncio.sleep(1)
                    
        except asyncio.CancelledError:
            logger.info(f"🛑 Tâche de surveillance annulée pour @{username}")
        except Exception as e:
            logger.error(f"❌ Erreur dans le moniteur @{username}: {e}")
        finally:
            await self.stop_monitor(username)
    
    async def stop_monitor(self, username: str) -> bool:
        """Arrête la surveillance d'un compte"""
        if username not in self.monitors:
            logger.warning(f"⚠️ Aucune surveillance active pour @{username}")
            return False
        
        try:
            monitor = self.monitors[username]
            await monitor.stop()
            
            # Annule la tâche
            if username in self.tasks:
                task = self.tasks[username]
                if not task.done():
                    task.cancel()
                    try:
                        await task
                    except asyncio.CancelledError:
                        pass
                del self.tasks[username]
            
            del self.monitors[username]
            logger.info(f"✅ Surveillance arrêtée pour @{username}")
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de l'arrêt de la surveillance pour @{username}: {e}")
            return False
    
    async def stop_all_monitors(self):
        """Arrête tous les moniteurs"""
        logger.info("🛑 Arrêt de tous les moniteurs...")
        usernames = list(self.monitors.keys())
        for username in usernames:
            await self.stop_monitor(username)
        logger.info("✅ Tous les moniteurs arrêtés")
    
    def get_monitor(self, username: str) -> Optional[TikTokMonitor]:
        """Récupère un moniteur"""
        return self.monitors.get(username)
    
    def is_monitoring(self, username: str) -> bool:
        """Vérifie si un compte est surveillé"""
        return username in self.monitors
    
    def get_active_monitors(self) -> list:
        """Retourne la liste des comptes surveillés"""
        return list(self.monitors.keys())


# Instance globale
monitor_manager = MonitorManager()
