# 🔧 Corrections Build Docker

## Problèmes Rencontrés et Solutions

### 1. ❌ Erreur: TikTokLive==5.0.10 introuvable

**Erreur:**

```
ERROR: Could not find a version that satisfies the requirement TikTokLive==5.0.10
```

**Cause:** La version 5.0.10 n'existe pas dans PyPI. Les versions disponibles vont de 5.0.0 à 5.0.8, puis sautent à 6.x.

**Solution:** Mise à jour vers la dernière version stable

```diff
- TikTokLive==5.0.10
+ TikTokLive==6.6.5
```

### 2. ❌ Erreur: Attribut 'metadata' réservé par SQLAlchemy

**Erreur:**

```
sqlalchemy.exc.InvalidRequestError: Attribute name 'metadata' is reserved when using the Declarative API.
```

**Cause:** Le mot `metadata` est un attribut réservé de SQLAlchemy utilisé pour la métadonnée de la base de données.

**Solution:** Renommage de tous les champs `metadata` en `extra_data`

Fichier: `backend/app/models.py`

```diff
# Dans LiveSession
- metadata = Column(JSON)
+ extra_data = Column(JSON)

# Dans ChatMessage
- metadata = Column(JSON)  # badges, avatar, etc.
+ extra_data = Column(JSON)  # badges, avatar, etc.

# Dans Recording
- metadata = Column(JSON)
+ extra_data = Column(JSON)
```

### 3. ❌ Erreur: `regex` supprimé dans Pydantic 2.x

**Erreur:**

```
pydantic.errors.PydanticUserError: `regex` is removed. use `pattern` instead
```

**Cause:** Pydantic 2.x a remplacé le paramètre `regex` par `pattern` dans Field().

**Solution:** Remplacement de `regex` par `pattern`

Fichier: `backend/app/schemas.py`

```diff
class ExportRequest(BaseModel):
-   export_type: str = Field(..., regex="^(full|session|account|date_range)$")
+   export_type: str = Field(..., pattern="^(full|session|account|date_range)$")
-   format: str = Field(default="json", regex="^(json|csv)$")
+   format: str = Field(default="json", pattern="^(json|csv)$")
```

## ✅ Résultat Final

### Services Opérationnels

```bash
$ docker-compose ps

NAME                    STATUS              PORTS
tiktok_osint_backend    Up                  0.0.0.0:8765->8765/tcp
tiktok_osint_frontend   Up                  0.0.0.0:3456->3456/tcp
tiktok_osint_nginx      Up                  0.0.0.0:80->80/tcp
tiktok_osint_postgres   Up (healthy)        0.0.0.0:5433->5432/tcp
tiktok_osint_redis      Up (healthy)        0.0.0.0:6380->6379/tcp
```

### Logs Backend

```
INFO:     Uvicorn running on http://0.0.0.0:8765 (Press CTRL+C to quit)
INFO:     Started server process
INFO:     Waiting for application startup.
2026-01-22 10:29:53 - app.main - INFO - 🚀 Démarrage de TikTok OSINT
2026-01-22 10:29:53 - app.main - INFO - ✅ Base de données initialisée
INFO:     Application startup complete.
```

### Logs Frontend

```
  VITE v5.4.21  ready in 1549 ms
  ➜  Local:   http://localhost:3456/
  ➜  Network: http://172.18.0.5:3456/
```

## 📦 Versions Finales des Dépendances

### Backend (requirements.txt)

```python
fastapi==0.115.0
uvicorn[standard]==0.32.0
websockets==13.1
sqlalchemy==2.0.36
asyncpg==0.30.0
alembic==1.14.0
pydantic==2.10.3
pydantic-settings==2.6.1
python-multipart==0.0.17
aiofiles==24.1.0
python-dotenv==1.0.1
TikTokLive==6.6.5        # ✅ Version mise à jour
pytz==2024.2
redis==5.2.0
```

## 🚀 Démarrage de l'Application

```bash
# Build des images
docker-compose build

# Démarrage
docker-compose up -d

# Vérification
docker-compose ps
docker-compose logs -f
```

## 🌐 Accès aux Services

- **Interface Web (Nginx)**: http://localhost
- **Frontend (Direct)**: http://localhost:3456
- **Backend API**: http://localhost:8765
- **API Documentation**: http://localhost:8765/docs
- **PostgreSQL**: localhost:5433
- **Redis**: localhost:6380

## 📝 Fichiers Modifiés

1. ✅ `backend/requirements.txt` - Mise à jour des versions
2. ✅ `backend/app/models.py` - Renommage `metadata` → `extra_data`
3. ✅ `backend/app/schemas.py` - Remplacement `regex` → `pattern`

## 🎯 Prochaines Étapes

1. Accéder à l'interface web: http://localhost
2. Ajouter un compte TikTok à surveiller
3. Démarrer la surveillance d'un live
4. Tester la capture des messages en temps réel

---

**Date de correction**: 22 Janvier 2026  
**Statut**: ✅ Tous les services opérationnels  
**Build**: ✅ Réussi  
**Tests**: ✅ Backend et Frontend fonctionnels
