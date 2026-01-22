"""
Service d'enregistrement de stream vidéo TikTok
Basé sur https://github.com/Michele0303/tiktok-live-recorder
"""
import asyncio
import aiohttp
import aiofiles
from pathlib import Path
from datetime import datetime
from typing import Optional
import logging
import subprocess
import json

from app.config import settings

logger = logging.getLogger(__name__)


class StreamRecorder:
    """Enregistreur de stream TikTok Live"""
    
    def __init__(self, username: str, room_id: str, session_id: int):
        self.username = username
        self.room_id = room_id
        self.session_id = session_id
        self.is_recording = False
        self.output_path: Optional[Path] = None
        self.process: Optional[asyncio.subprocess.Process] = None
        self.http_session: Optional[aiohttp.ClientSession] = None
        
    async def get_live_stream_url(self) -> Optional[str]:
        """
        Récupère l'URL du stream FLV de meilleure qualité
        Basé sur TikTokAPI.get_live_url()
        """
        try:
            if not self.http_session:
                self.http_session = aiohttp.ClientSession()
            
            # URL de l'API TikTok Webcast
            url = f"https://webcast.tiktok.com/webcast/room/info/?aid=1988&room_id={self.room_id}"
            
            async with self.http_session.get(url) as response:
                if response.status != 200:
                    logger.error(f"Erreur lors de la récupération de l'URL du stream: {response.status}")
                    return None
                
                data = await response.json()
                
                # Vérification des erreurs
                if "This account is private" in str(data):
                    logger.error("Le compte est privé")
                    return None
                
                stream_url_data = data.get("data", {}).get("stream_url", {})
                
                # Extraction du SDK data
                sdk_data_str = (
                    stream_url_data.get("live_core_sdk_data", {})
                    .get("pull_data", {})
                    .get("stream_data")
                )
                
                if not sdk_data_str:
                    logger.warning("Pas de SDK stream data, utilisation des URLs legacy")
                    # Fallback vers les anciennes URLs
                    return (
                        stream_url_data.get("flv_pull_url", {}).get("FULL_HD1") or
                        stream_url_data.get("flv_pull_url", {}).get("HD1") or
                        stream_url_data.get("flv_pull_url", {}).get("SD2") or
                        stream_url_data.get("flv_pull_url", {}).get("SD1") or
                        stream_url_data.get("rtmp_pull_url", "")
                    )
                
                # Parse SDK data pour trouver la meilleure qualité
                sdk_data = json.loads(sdk_data_str).get("data", {})
                qualities = (
                    stream_url_data.get("live_core_sdk_data", {})
                    .get("pull_data", {})
                    .get("options", {})
                    .get("qualities", [])
                )
                
                if not qualities:
                    logger.warning("Pas de qualités trouvées dans le stream data")
                    return None
                
                # Création du mapping level -> quality
                level_map = {q["sdk_key"]: q["level"] for q in qualities}
                
                # Recherche de la meilleure qualité FLV
                best_level = -1
                best_flv = None
                
                for sdk_key, entry in sdk_data.items():
                    level = level_map.get(sdk_key, -1)
                    stream_main = entry.get("main", {})
                    if level > best_level:
                        best_level = level
                        best_flv = stream_main.get("flv")
                
                if best_flv:
                    logger.info(f"🎬 Stream URL trouvée (qualité level: {best_level})")
                    return best_flv
                
                logger.warning("Aucune URL FLV trouvée")
                return None
                
        except Exception as e:
            logger.error(f"❌ Erreur lors de la récupération de l'URL du stream: {e}")
            return None
    
    async def start_recording(self) -> bool:
        """
        Démarre l'enregistrement du stream
        """
        try:
            # Récupération de l'URL du stream
            stream_url = await self.get_live_stream_url()
            if not stream_url:
                logger.error("Impossible de récupérer l'URL du stream")
                return False
            
            # Création du dossier de sortie
            recording_dir = Path(settings.RECORDINGS_PATH) / str(self.session_id)
            recording_dir.mkdir(parents=True, exist_ok=True)
            
            # Nom du fichier
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            flv_file = recording_dir / f"TK_{self.username}_{timestamp}_flv.mp4"
            self.output_path = recording_dir / f"TK_{self.username}_{timestamp}.mp4"
            
            logger.info(f"🎥 Démarrage de l'enregistrement: {self.output_path}")
            
            # Téléchargement du stream avec aiohttp
            self.is_recording = True
            buffer_size = 512 * 1024  # 512 KB
            
            async with aiofiles.open(flv_file, 'wb') as out_file:
                async with self.http_session.get(stream_url) as response:
                    if response.status != 200:
                        logger.error(f"Erreur lors du téléchargement du stream: {response.status}")
                        self.is_recording = False
                        return False
                    
                    buffer = bytearray()
                    async for chunk in response.content.iter_chunked(4096):
                        if not self.is_recording:
                            break
                        
                        buffer.extend(chunk)
                        if len(buffer) >= buffer_size:
                            await out_file.write(buffer)
                            buffer.clear()
                    
                    # Écriture du reste du buffer
                    if buffer:
                        await out_file.write(buffer)
            
            logger.info(f"📹 Enregistrement FLV terminé: {flv_file}")
            
            # Conversion FLV -> MP4 avec ffmpeg
            await self.convert_flv_to_mp4(flv_file)
            
            return True
            
        except Exception as e:
            logger.error(f"❌ Erreur lors de l'enregistrement: {e}")
            self.is_recording = False
            return False
    
    async def convert_flv_to_mp4(self, flv_file: Path):
        """
        Convertit le fichier FLV en MP4 avec ffmpeg
        """
        try:
            logger.info(f"🔄 Conversion de {flv_file.name} en MP4...")
            
            # Attendre que le fichier soit complètement écrit
            await asyncio.sleep(2)
            
            # Commande ffmpeg pour la conversion
            cmd = [
                'ffmpeg',
                '-i', str(flv_file),
                '-c', 'copy',  # Copie sans réencodage
                '-y',  # Écraser si existe
                str(self.output_path)
            ]
            
            process = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE
            )
            
            stdout, stderr = await process.communicate()
            
            if process.returncode == 0:
                logger.info(f"✅ Conversion terminée: {self.output_path}")
                # Suppression du fichier FLV original
                flv_file.unlink()
            else:
                logger.error(f"❌ Erreur lors de la conversion: {stderr.decode()}")
                
        except Exception as e:
            logger.error(f"❌ Erreur lors de la conversion FLV->MP4: {e}")
    
    async def stop_recording(self):
        """
        Arrête l'enregistrement en cours
        """
        logger.info("🛑 Arrêt de l'enregistrement...")
        self.is_recording = False
        
        # Attente de la fin de l'enregistrement
        await asyncio.sleep(2)
        
        if self.http_session and not self.http_session.closed:
            await self.http_session.close()
    
    def get_recording_info(self) -> dict:
        """
        Retourne les informations sur l'enregistrement
        """
        return {
            "username": self.username,
            "room_id": self.room_id,
            "session_id": self.session_id,
            "is_recording": self.is_recording,
            "output_path": str(self.output_path) if self.output_path else None,
            "file_exists": self.output_path.exists() if self.output_path else False,
            "file_size": self.output_path.stat().st_size if self.output_path and self.output_path.exists() else 0
        }
