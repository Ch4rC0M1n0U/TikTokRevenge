# 🎯 TikTok OSINT - Système de Surveillance de Lives

Application complète de surveillance et d'enregistrement de lives TikTok avec interface web professionnelle, stockage PostgreSQL et architecture self-hosted.

![TikTok OSINT](https://img.shields.io/badge/TikTok-OSINT-black?style=for-the-badge&logo=tiktok)
![Python](https://img.shields.io/badge/Python-3.11-blue?style=for-the-badge&logo=python)
![Vue.js](https://img.shields.io/badge/Vue.js-3-green?style=for-the-badge&logo=vue.js)
![Docker](https://img.shields.io/badge/Docker-Ready-blue?style=for-the-badge&logo=docker)
![License](https://img.shields.io/badge/License-Educational-orange?style=for-the-badge)

## ✨ Fonctionnalités

✅ **Interface Web Professionnelle** (Vue.js 3 + Tailwind CSS)

- Dashboard en temps réel avec statistiques
- Gestion multi-comptes
- Vue détaillée des sessions avec chat en direct
- Recherche avancée dans les messages et événements
- Export de données au format JSON

✅ **Surveillance en Temps Réel**

- WebSocket pour mises à jour instantanées
- Capture automatique des messages de chat
- Enregistrement de tous les événements (gifts, likes, follows, etc.)
- Surveillance simultanée de plusieurs comptes

✅ **Stockage Professionnel**

- PostgreSQL avec schéma optimisé
- Index pour recherche rapide
- Export JSON complet avec toutes les métadonnées
- Stockage des enregistrements vidéo (prévu)

✅ **Architecture Self-Hosted**

- Conteneurisé avec Docker Compose
- Nginx reverse proxy avec rate limiting
- Ports non-standards pour éviter les conflits
- Isolation réseau Docker

✅ **Scalabilité**

- Architecture modulaire
- Facile d'ajouter de nouvelles fonctionnalités
- Support de plusieurs moniteurs simultanés
- Optimisé pour les performances

## 🏗️ Architecture

```
┌─────────────────────────────────────────┐
│        Nginx (Reverse Proxy)            │
│          Port 80 / Port 443             │
└────────────────┬────────────────────────┘
                 │
    ┌────────────┴────────────┐
    │                          │
┌───▼────┐                ┌───▼────┐
│Frontend│                │Backend │
│Vue.js 3│◄──WebSocket───►│FastAPI │
│:3456   │                │:8765   │
└────────┘                └────┬───┘
                               │
              ┌────────────────┴────────┐
              │                          │
         ┌────▼────┐               ┌────▼────┐
         │  Redis  │               │PostgreSQL│
         │ :6380   │               │  :5433   │
         └─────────┘               └──────────┘
```

## 🚀 Installation Rapide

### Prérequis

- Docker et Docker Compose installés
- Ports 80, 3456, 8765, 5433, 6380 disponibles

### 1. Cloner et configurer

```bash
# Vous êtes déjà dans le dossier du projet
# Copier le fichier d'environnement
cp .env.example .env

# Éditer .env et configurer vos variables
nano .env
```

**Variables importantes à configurer:**

- `POSTGRES_PASSWORD`: Mot de passe sécurisé pour PostgreSQL
- `SECRET_KEY`: Clé secrète pour l'application (générez-en une unique)

### 2. Démarrer l'application

```bash
# Option 1: Utiliser le script automatique
./start.sh

# Option 2: Manuellement
docker-compose up -d

# Vérifier les logs
docker-compose logs -f

# Vérifier le statut
docker-compose ps
```

### 3. Accéder à l'application

Accédez à l'application via:

```
http://localhost
```

Ou directement au frontend (développement):

```
http://localhost:3456
```

## 📖 Guide d'Utilisation

### 1. Ajouter un compte à surveiller

1. Ouvrez le dashboard
2. Cliquez sur "**Ajouter un compte**"
3. Entrez le nom d'utilisateur TikTok (sans le @)
4. Cochez "Démarrer la surveillance immédiatement" si souhaité
5. Cliquez sur "**Ajouter**"

### 2. Démarrer/Arrêter la surveillance

- Dans le dashboard, utilisez les boutons ▶️ (Play) / ⏹️ (Stop) à côté de chaque compte
- La surveillance démarre automatiquement quand le compte lance un live
- Tous les messages et événements sont capturés en temps réel

### 3. Consulter les sessions live

1. Allez dans "**Sessions Live**"
2. Parcourez l'historique de toutes les sessions
3. Cliquez sur une session pour voir les détails complets
4. Consultez le chat en temps réel avec timestamps
5. Voyez les statistiques (messages, likes, spectateurs max)

### 4. Rechercher dans les données

1. Allez dans "**Recherche**"
2. Entrez votre requête de recherche
3. Filtrez par:
   - Texte dans les messages
   - Nom d'utilisateur
   - Plage de dates
4. Parcourez les résultats avec liens directs vers les sessions

### 5. Exporter les données

1. Allez dans "**Exports**"
2. Cliquez sur "**Nouvel export**"
3. Choisissez le type:
   - **Export complet**: Toutes les données
   - **Par période**: Données d'une plage de dates spécifique
4. Sélectionnez le format (JSON)
5. Attendez la génération (visible dans la liste)
6. Téléchargez le fichier JSON une fois terminé

## 🔧 Configuration Avancée

### Modifier les ports

Si les ports par défaut sont déjà utilisés, modifiez-les dans `.env`:

```env
BACKEND_PORT=8765    # API Backend
FRONTEND_PORT=3456   # Interface Web
POSTGRES_PORT=5433   # PostgreSQL (externe)
REDIS_PORT=6380      # Redis (externe)
```

Puis dans `docker-compose.yml`, ajustez les mappings de ports.

### Augmenter le nombre de moniteurs simultanés

Dans `.env`:

```env
MAX_CONCURRENT_MONITORS=20  # Augmentez selon vos besoins
```

## 📊 Structure de la Base de Données

### Tables principales

| Table               | Description                                       |
| ------------------- | ------------------------------------------------- |
| **tiktok_accounts** | Comptes TikTok surveillés                         |
| **live_sessions**   | Sessions de live enregistrées                     |
| **chat_messages**   | Messages du chat avec métadonnées complètes       |
| **live_events**     | Événements (gifts, likes, follows, joins, shares) |
| **recordings**      | Enregistrements vidéo (fonctionnalité future)     |
| **exports**         | Historique des exports générés                    |

### Index optimisés

- ✅ Index full-text sur les messages
- ✅ Index composés pour recherches temporelles
- ✅ Index sur les usernames pour recherche rapide
- ✅ Index sur session_id pour jointures optimisées

## 🛠️ Commandes Docker Utiles

```bash
# ========== Gestion des services ==========

# Démarrer tous les services
docker-compose up -d

# Démarrer un service spécifique
docker-compose up -d backend

# Arrêter tous les services
docker-compose down

# Arrêter et supprimer les volumes (⚠️ perte de données)
docker-compose down -v

# Redémarrer tous les services
docker-compose restart

# Redémarrer un service spécifique
docker-compose restart backend

# ========== Logs et debug ==========

# Voir les logs de tous les services
docker-compose logs -f

# Voir les logs d'un service spécifique
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f postgres

# Voir les 100 dernières lignes
docker-compose logs --tail=100 backend

# ========== Reconstruire ==========

# Reconstruire les images (après modification du code)
docker-compose build --no-cache

# Reconstruire et redémarrer
docker-compose up -d --build

# ========== Base de données ==========

# Accéder à PostgreSQL
docker-compose exec postgres psql -U tiktok_osint -d tiktok_osint

# Voir les tables
docker-compose exec postgres psql -U tiktok_osint -d tiktok_osint -c "\dt"

# Faire un backup
docker-compose exec postgres pg_dump -U tiktok_osint tiktok_osint > backup.sql

# Restaurer un backup
docker-compose exec -T postgres psql -U tiktok_osint -d tiktok_osint < backup.sql

# ========== Inspection ==========

# Voir le statut des conteneurs
docker-compose ps

# Voir les ressources utilisées
docker stats

# Inspecter un conteneur
docker-compose exec backend bash
docker-compose exec frontend sh

# ========== Nettoyage ==========

# Nettoyer les images inutilisées
docker system prune -a

# Nettoyer les volumes non utilisés
docker volume prune
```

## 🔒 Sécurité

### Mesures implémentées

- ✅ **Rate limiting**: Nginx limite les requêtes abusives
- ✅ **Headers de sécurité**: X-Frame-Options, CSP, etc.
- ✅ **Ports non-standards**: Évite les scans automatisés
- ✅ **Isolation réseau**: Réseau Docker privé
- ✅ **Gestion des secrets**: Variables d'environnement

### Recommandations

1. **Changez tous les mots de passe par défaut**

   ```env
   POSTGRES_PASSWORD=votre_mot_de_passe_fort_unique
   SECRET_KEY=générez_une_clé_aléatoire_de_32_caractères
   ```

2. **Activez HTTPS en production**
   - Utilisez Let's Encrypt avec Certbot
   - Configurez nginx pour HTTPS
   - Redirigez HTTP vers HTTPS

3. **Configurez des backups automatiques**

   ```bash
   # Ajoutez un cron job
   0 2 * * * /path/to/backup.sh /path/to/backups
   ```

4. **Surveillez les logs régulièrement**

   ```bash
   docker-compose logs --since 24h | grep -i error
   ```

5. **Limitez les IP autorisées** (optionnel)
   Dans `nginx.conf`, ajoutez:

   ```nginx
   allow your.specific.ip;
   deny all;
   ```

6. **Mettez à jour régulièrement**
   ```bash
   git pull
   docker-compose pull
   docker-compose up -d --build
   ```

## 📝 API Documentation

### Endpoints Principaux

#### Lives & Monitoring

| Méthode | Endpoint                             | Description                  |
| ------- | ------------------------------------ | ---------------------------- |
| `GET`   | `/api/lives/accounts`                | Liste tous les comptes       |
| `POST`  | `/api/lives/accounts`                | Ajoute un nouveau compte     |
| `POST`  | `/api/lives/monitor/start`           | Démarre la surveillance      |
| `POST`  | `/api/lives/monitor/stop/{username}` | Arrête la surveillance       |
| `GET`   | `/api/lives/monitor/status`          | Statut de tous les moniteurs |
| `GET`   | `/api/lives/sessions`                | Liste toutes les sessions    |
| `GET`   | `/api/lives/sessions/{id}`           | Détails d'une session        |
| `GET`   | `/api/lives/sessions/{id}/messages`  | Messages d'une session       |

#### Recherche

| Méthode | Endpoint                                | Description               |
| ------- | --------------------------------------- | ------------------------- |
| `POST`  | `/api/search/`                          | Recherche avancée         |
| `GET`   | `/api/search/stats/{session_id}`        | Statistiques détaillées   |
| `GET`   | `/api/search/users/{username}/activity` | Activité d'un utilisateur |

#### Exports

| Méthode  | Endpoint                     | Description           |
| -------- | ---------------------------- | --------------------- |
| `POST`   | `/api/exports/`              | Créer un export       |
| `GET`    | `/api/exports/`              | Liste des exports     |
| `GET`    | `/api/exports/{id}`          | Détails d'un export   |
| `GET`    | `/api/exports/{id}/download` | Télécharger un export |
| `DELETE` | `/api/exports/{id}`          | Supprimer un export   |

#### WebSocket

```javascript
// Connexion WebSocket
const ws = new WebSocket('ws://localhost/ws');

// Types de messages reçus:
{
  "type": "live_start",     // Démarrage d'un live
  "type": "live_end",       // Fin d'un live
  "type": "chat_message",   // Nouveau message chat
  "type": "live_event",     // Événement (gift, like, etc.)
  "type": "stats_update"    // Mise à jour des stats
}
```

### Exemples d'utilisation

#### Ajouter un compte

```bash
curl -X POST http://localhost/api/lives/accounts \
  -H "Content-Type: application/json" \
  -d '{"username": "example_user"}'
```

#### Démarrer la surveillance

```bash
curl -X POST http://localhost/api/lives/monitor/start \
  -H "Content-Type: application/json" \
  -d '{"username": "example_user"}'
```

#### Rechercher des messages

```bash
curl -X POST http://localhost/api/search/ \
  -H "Content-Type: application/json" \
  -d '{
    "query": "hello",
    "search_in": ["messages"],
    "limit": 50
  }'
```

## 🐛 Dépannage

### Les services ne démarrent pas

```bash
# 1. Vérifier les logs détaillés
docker-compose logs

# 2. Vérifier les ports disponibles
sudo netstat -tulpn | grep -E '(3456|8765|5433|6380)'

# 3. Arrêter et redémarrer proprement
docker-compose down
docker-compose up -d

# 4. Vérifier l'état des conteneurs
docker-compose ps
```

### La base de données ne se connecte pas

```bash
# Vérifier que PostgreSQL est prêt
docker-compose exec postgres pg_isready -U tiktok_osint

# Tester la connexion
docker-compose exec postgres psql -U tiktok_osint -d tiktok_osint -c "SELECT 1;"

# Voir les logs PostgreSQL
docker-compose logs postgres

# Recréer la base de données (⚠️ perte de données)
docker-compose down -v
docker-compose up -d
```

### WebSocket ne se connecte pas

```bash
# 1. Vérifier que nginx fonctionne
curl http://localhost/health

# 2. Tester le backend directement
curl http://localhost:8765/health

# 3. Vérifier les logs nginx
docker-compose logs nginx

# 4. Tester la connexion WebSocket
wscat -c ws://localhost/ws
```

### L'interface ne charge pas

```bash
# Vérifier que le frontend démarre
docker-compose logs frontend

# Vérifier l'accès
curl http://localhost:3456

# Reconstruire le frontend
docker-compose build --no-cache frontend
docker-compose up -d frontend
```

### Problèmes de permissions

```bash
# Donner les bonnes permissions aux dossiers
sudo chown -R $USER:$USER ./data
chmod -R 755 ./data

# Recréer les volumes
docker-compose down -v
docker-compose up -d
```

## 🔄 Mises à Jour

### Procédure de mise à jour

```bash
# 1. Faire un backup complet
./backup.sh ./backups

# 2. Arrêter les services
docker-compose down

# 3. Mettre à jour le code (si depuis Git)
git pull

# 4. Reconstruire les images
docker-compose build --no-cache

# 5. Redémarrer
docker-compose up -d

# 6. Vérifier les logs
docker-compose logs -f

# 7. En cas de problème, restaurer
./restore.sh ./backups/tiktok_osint_backup_YYYYMMDD_HHMMSS.tar.gz
```

## 📦 Structure du Projet

```
TikTokRevenge/
├── backend/                 # Backend FastAPI
│   ├── app/
│   │   ├── main.py         # Application principale
│   │   ├── config.py       # Configuration
│   │   ├── database.py     # Connexion DB
│   │   ├── models.py       # Modèles SQLAlchemy
│   │   ├── schemas.py      # Schémas Pydantic
│   │   ├── routers/        # Routes API
│   │   │   ├── lives.py
│   │   │   ├── recordings.py
│   │   │   ├── search.py
│   │   │   └── exports.py
│   │   └── services/       # Services métier
│   │       ├── websocket_manager.py
│   │       ├── tiktok_monitor.py
│   │       └── monitor_manager.py
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/               # Frontend Vue.js 3
│   ├── src/
│   │   ├── App.vue
│   │   ├── main.js
│   │   ├── style.css
│   │   ├── api/           # Client API
│   │   ├── views/         # Pages
│   │   │   ├── Dashboard.vue
│   │   │   ├── Sessions.vue
│   │   │   ├── SessionDetail.vue
│   │   │   ├── Search.vue
│   │   │   └── Exports.vue
│   │   ├── router/        # Routage
│   │   └── stores/        # État Pinia
│   ├── Dockerfile
│   ├── package.json
│   ├── vite.config.js
│   └── tailwind.config.js
├── nginx/
│   └── nginx.conf         # Configuration Nginx
├── docker-compose.yml     # Orchestration Docker
├── .env.example          # Template variables d'environnement
├── .gitignore
├── start.sh              # Script de démarrage
├── backup.sh             # Script de sauvegarde
├── restore.sh            # Script de restauration
└── README.md             # Ce fichier
```

## 🤝 Contribution

Les contributions sont les bienvenues! Pour contribuer:

1. Fork le projet
2. Créez une branche (`git checkout -b feature/AmazingFeature`)
3. Committez vos changements (`git commit -m 'Add AmazingFeature'`)
4. Push vers la branche (`git push origin feature/AmazingFeature`)
5. Ouvrez une Pull Request

### Idées d'améliorations

- [ ] Enregistrement vidéo des lives (via ffmpeg)
- [ ] Support TypeScript pour le backend
- [ ] Analyse de sentiment des messages
- [ ] Graphiques de statistiques en temps réel
- [ ] Support multi-langues
- [ ] Système d'alertes configurable
- [ ] Export en formats CSV et Excel
- [ ] API d'authentification avec JWT
- [ ] Dashboard mobile responsive
- [ ] Intégration avec d'autres plateformes (YouTube, Twitch)

## 📄 Licence

Ce projet est fourni à des fins **éducatives et de recherche OSINT uniquement**.

## ⚠️ Avertissement Légal

**IMPORTANT**: Lisez attentivement avant utilisation.

- ✅ Ce projet est destiné à des fins de **recherche OSINT légale**
- ✅ Respectez les **Conditions d'Utilisation de TikTok**
- ✅ Respectez les **lois sur la protection des données** (RGPD, etc.)
- ⚠️ **N'utilisez PAS** pour harcèlement, stalking ou activités illégales
- ⚠️ **Vous êtes responsable** de l'utilisation que vous faites de cet outil
- ⚠️ Les auteurs **ne sont pas responsables** des utilisations abusives

### Bonnes pratiques

1. N'enregistrez que des données **publiques**
2. Ne partagez pas les données collectées sans consentement
3. Utilisez uniquement pour des **fins légitimes** (journalisme, recherche académique, etc.)
4. Respectez la **vie privée** des individus
5. Informez-vous sur vos **obligations légales** locales

## 📧 Support & Contact

### Obtenir de l'aide

- 🐛 **Bugs**: Ouvrez une [issue sur GitHub](https://github.com/Ch4rC0M1n0U/TikTokRevenge/issues)
- 💬 **Questions**: Utilisez les [Discussions GitHub](https://github.com/Ch4rC0M1n0U/TikTokRevenge/discussions)
- 📖 **Documentation**: Consultez le [Wiki](https://github.com/Ch4rC0M1n0U/TikTokRevenge/wiki)

### Resources

- [TikTokLive Documentation](https://github.com/isaackogan/TikTokLive)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Vue.js 3 Documentation](https://vuejs.org/)
- [Tailwind CSS Documentation](https://tailwindcss.com/)
- [Docker Documentation](https://docs.docker.com/)

---

**Développé avec ❤️ pour la communauté OSINT**

_Dernière mise à jour: Janvier 2026_
