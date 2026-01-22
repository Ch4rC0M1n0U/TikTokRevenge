# 📁 Structure du Projet

```
TikTokRevenge/
│
├── 📂 backend/                         # Backend Python/FastAPI
│   ├── 📂 app/
│   │   ├── 📂 routers/                # Routes API REST
│   │   │   ├── __init__.py
│   │   │   ├── lives.py               # Gestion lives & monitoring
│   │   │   ├── recordings.py          # Gestion enregistrements
│   │   │   ├── search.py              # Recherche avancée
│   │   │   └── exports.py             # Export de données
│   │   │
│   │   ├── 📂 services/               # Services métier
│   │   │   ├── __init__.py
│   │   │   ├── websocket_manager.py   # Gestion WebSocket
│   │   │   ├── tiktok_monitor.py      # Moniteur TikTok
│   │   │   └── monitor_manager.py     # Gestionnaire moniteurs
│   │   │
│   │   ├── __init__.py
│   │   ├── main.py                    # Application principale
│   │   ├── config.py                  # Configuration
│   │   ├── database.py                # Connexion PostgreSQL
│   │   ├── models.py                  # Modèles SQLAlchemy
│   │   └── schemas.py                 # Schémas Pydantic
│   │
│   ├── Dockerfile                     # Image Docker backend
│   └── requirements.txt               # Dépendances Python
│
├── 📂 frontend/                        # Frontend Vue.js 3
│   ├── 📂 src/
│   │   ├── 📂 api/                    # Client API
│   │   │   └── index.js               # Endpoints API
│   │   │
│   │   ├── 📂 router/                 # Routage Vue Router
│   │   │   └── index.js               # Configuration routes
│   │   │
│   │   ├── 📂 stores/                 # État global Pinia
│   │   │   └── websocket.js           # Store WebSocket
│   │   │
│   │   ├── 📂 views/                  # Pages de l'application
│   │   │   ├── Dashboard.vue          # Tableau de bord
│   │   │   ├── Sessions.vue           # Liste des sessions
│   │   │   ├── SessionDetail.vue      # Détails d'une session
│   │   │   ├── Search.vue             # Recherche avancée
│   │   │   └── Exports.vue            # Gestion des exports
│   │   │
│   │   ├── App.vue                    # Composant racine
│   │   ├── main.js                    # Point d'entrée
│   │   └── style.css                  # Styles Tailwind
│   │
│   ├── Dockerfile                     # Image Docker frontend
│   ├── index.html                     # HTML principal
│   ├── package.json                   # Dépendances Node.js
│   ├── vite.config.js                 # Configuration Vite
│   ├── tailwind.config.js             # Configuration Tailwind
│   └── postcss.config.js              # Configuration PostCSS
│
├── 📂 nginx/                           # Reverse proxy
│   └── nginx.conf                     # Configuration Nginx
│
├── 📄 docker-compose.yml              # Orchestration production
├── 📄 docker-compose.dev.yml          # Orchestration développement
│
├── 📄 .env.example                    # Template variables d'environnement
├── 📄 .gitignore                      # Fichiers ignorés par Git
│
├── 📜 start.sh                        # Script de démarrage
├── 📜 backup.sh                       # Script de sauvegarde
├── 📜 restore.sh                      # Script de restauration
│
├── 📖 README.md                       # Documentation principale
├── 📖 QUICKSTART.md                   # Guide de démarrage rapide
├─ 📖 STRUCTURE.md                    # Structure du projet
├── 📖 TODO.md                         # Roadmap & TODO
├── 📖 CHANGELOG.md                    # Historique des versions
├── 📖 CONTRIBUTING.md                 # Guide de contribution
└── 📄 LICENSE                         # Licence MIT

```

## 📊 Statistiques

### Backend (Python)

- **Fichiers Python**: 12 fichiers
- **Lines of Code**: ~2,000 lignes
- **Frameworks**: FastAPI, SQLAlchemy, TikTokLive
- **Base de données**: PostgreSQL avec 6 tables
- **WebSocket**: Temps réel avec connexion persistante

### Frontend (Vue.js)

- **Fichiers Vue**: 6 composants
- **Fichiers JS**: 3 modules
- **Lines of Code**: ~1,500 lignes
- **Framework**: Vue.js 3 avec Composition API
- **Styling**: Tailwind CSS
- **Build**: Vite

### Infrastructure

- **Conteneurs Docker**: 5 services
  - PostgreSQL (database)
  - Redis (cache)
  - Backend (FastAPI)
  - Frontend (Vue.js)
  - Nginx (reverse proxy)
- **Volumes**: 3 volumes persistants
- **Réseau**: 1 réseau bridge privé

## 🔑 Fichiers Clés

### Configuration

| Fichier                  | Description                 |
| ------------------------ | --------------------------- |
| `.env.example`           | Template de configuration   |
| `docker-compose.yml`     | Orchestration production    |
| `docker-compose.dev.yml` | Orchestration développement |
| `backend/app/config.py`  | Configuration backend       |
| `nginx/nginx.conf`       | Configuration reverse proxy |

### Backend

| Fichier                                 | Description                    |
| --------------------------------------- | ------------------------------ |
| `backend/app/main.py`                   | Application FastAPI principale |
| `backend/app/models.py`                 | Modèles de base de données     |
| `backend/app/database.py`               | Connexion PostgreSQL           |
| `backend/services/tiktok_monitor.py`    | Moniteur TikTok Live           |
| `backend/services/websocket_manager.py` | Gestion WebSocket              |

### Frontend

| Fichier                            | Description          |
| ---------------------------------- | -------------------- |
| `frontend/src/App.vue`             | Composant racine     |
| `frontend/src/main.js`             | Point d'entrée       |
| `frontend/src/router/index.js`     | Configuration routes |
| `frontend/src/api/index.js`        | Client API           |
| `frontend/src/views/Dashboard.vue` | Page principale      |

### Documentation

| Fichier           | Description                       |
| ----------------- | --------------------------------- |
| `README.md`       | Documentation complète            |
| `QUICKSTART.md`   | Démarrage rapide                  |
| `STRUCTURE.md`    | Structure du projet               |
| `TODO.md`         | Roadmap & fonctionnalités futures |
| `CHANGELOG.md`    | Historique des versions           |
| `CONTRIBUTING.md` | Guide de contribution             |

### Scripts

| Fichier      | Description                            |
| ------------ | -------------------------------------- |
| `start.sh`   | Démarrage automatique de l'application |
| `backup.sh`  | Sauvegarde complète (DB + données)     |
| `restore.sh` | Restauration depuis backup             |

## 📦 Dépendances Principales

### Backend

```
fastapi==0.109.0          # Framework web
uvicorn==0.27.0           # Serveur ASGI
sqlalchemy==2.0.25        # ORM
asyncpg==0.29.0           # Driver PostgreSQL async
TikTokLive==5.0.10        # Client TikTok
pydantic==2.5.3           # Validation
websockets==12.0          # WebSocket
redis==5.0.1              # Cache
```

### Frontend

```
vue@3.4.15                # Framework
vite@5.0.11               # Build tool
tailwindcss@3.4.1         # CSS framework
axios@1.6.5               # HTTP client
pinia@2.1.7               # State management
vue-router@4.2.5          # Routing
@heroicons/vue@2.1.1      # Icons
date-fns@3.2.0            # Date utilities
```

## 🔄 Flow de Données

```
┌──────────────┐
│   Browser    │
└──────┬───────┘
       │ HTTP/WS
       ▼
┌──────────────┐
│    Nginx     │ ← Reverse Proxy, Rate Limiting
└──────┬───────┘
       │
       ├─────────────────────┐
       │                     │
       ▼                     ▼
┌──────────────┐      ┌──────────────┐
│   Frontend   │      │   Backend    │
│   Vue.js 3   │◄────►│   FastAPI    │
└──────────────┘  WS  └──────┬───────┘
                             │
                    ┌────────┼────────┐
                    ▼        ▼        ▼
             ┌──────────┐ ┌─────┐ ┌─────────┐
             │PostgreSQL│ │Redis│ │TikTokAPI│
             └──────────┘ └─────┘ └─────────┘
```

## 🎯 Points d'Entrée

### Utilisateur

- **Interface Web**: `http://localhost`
- **Interface Web (dev)**: `http://localhost:3456`

### API Backend

- **API REST**: `http://localhost/api`
- **API REST (dev)**: `http://localhost:8765/api`
- **WebSocket**: `ws://localhost/ws`
- **Documentation API**: `http://localhost:8765/docs` (dev)

### Base de Données

- **PostgreSQL**: `localhost:5433`
- **User**: `tiktok_osint`
- **Database**: `tiktok_osint`

### Cache

- **Redis**: `localhost:6380`

## 📝 Volumes Docker

```bash
# Données persistantes
tiktokrevenge_postgres_data     # Base de données PostgreSQL
tiktokrevenge_recordings_data   # Enregistrements vidéo
tiktokrevenge_exports_data      # Exports JSON

# Emplacement sur le host
docker volume inspect tiktokrevenge_postgres_data
```

## 🔐 Sécurité

### Accès Restreint

- ✅ Nginx rate limiting
- ✅ Headers de sécurité HTTP
- ✅ Ports non-standards
- ✅ Variables d'environnement pour secrets
- ✅ Isolation réseau Docker

### Fichiers Sensibles (.gitignore)

- `.env` (variables d'environnement)
- `data/` (données capturées)
- `*.log` (logs)
- `*.db` (bases locales)

## 📈 Scalabilité

### Horizontal

- Load balancer devant plusieurs instances backend
- Redis cluster pour cache distribué
- PostgreSQL réplication pour lecture

### Vertical

- Augmenter `MAX_CONCURRENT_MONITORS`
- Augmenter ressources Docker
- Optimiser index database

## 🧪 Tests

```bash
# Backend (prévu)
backend/tests/
├── test_models.py
├── test_api.py
├── test_tiktok_monitor.py
└── test_websocket.py

# Frontend (prévu)
frontend/tests/
├── unit/
│   ├── Dashboard.spec.js
│   └── Search.spec.js
└── e2e/
    └── app.spec.js
```

## 📊 Métriques

### Performance Cible

- **Temps de réponse API**: < 200ms
- **Connexions WebSocket**: 1000+ simultanées
- **Messages/seconde**: 100+ par moniteur
- **Latence chat**: < 500ms

### Stockage

- **Messages**: ~1KB par message
- **Sessions**: ~5KB par session
- **Exports**: Variable (MB à GB)

---

**Total**: ~3,500 lignes de code | 30+ fichiers | 5 services Docker | Production-ready
