# Changelog

Tous les changements notables de ce projet seront documentés dans ce fichier.

Le format est basé sur [Keep a Changelog](https://keepachangelog.com/fr/1.0.0/),
et ce projet adhère au [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-01-22

### ✨ Ajouté

#### Backend

- Application FastAPI complète avec WebSocket
- Intégration TikTokLive pour capture en temps réel
- Modèles SQLAlchemy pour PostgreSQL
- Schémas Pydantic pour validation
- Système de monitoring multi-comptes
- Capture automatique des messages de chat
- Capture des événements (gifts, likes, follows, shares, joins)
- API REST complète pour:
  - Gestion des comptes TikTok
  - Démarrage/arrêt des surveillances
  - Consultation des sessions live
  - Recherche avancée dans les données
  - Exports JSON
- WebSocket pour mises à jour en temps réel
- Service de gestion des moniteurs avec limite configurable
- Buffer de messages pour optimisation des écritures DB

#### Frontend

- Interface Vue.js 3 avec Composition API
- Design moderne avec Tailwind CSS
- Dashboard avec statistiques temps réel:
  - Surveillances actives
  - Lives en cours
  - Sessions enregistrées
  - Messages capturés
- Page de gestion des comptes:
  - Ajout/suppression de comptes
  - Démarrage/arrêt de surveillance
  - Statut en temps réel
- Page des sessions live:
  - Liste des sessions enregistrées
  - Filtres par compte et statut
  - Pagination
- Page de détails de session:
  - Informations complètes de la session
  - Chat en temps réel avec scroll
  - Recherche dans les messages
  - Statistiques détaillées
- Page de recherche avancée:
  - Recherche full-text dans messages
  - Filtres par dates
  - Filtres par utilisateur
  - Résultats avec liens vers sessions
- Page d'exports:
  - Création d'exports JSON
  - Export complet ou par période
  - Téléchargement des exports
  - Gestion de l'historique
- Notifications toast en temps réel
- Indicateurs visuels pour lives en cours
- Client WebSocket avec reconnexion automatique

#### Base de Données

- Schéma PostgreSQL optimisé avec:
  - Table `tiktok_accounts` pour comptes surveillés
  - Table `live_sessions` pour sessions live
  - Table `chat_messages` pour messages capturés
  - Table `live_events` pour événements
  - Table `recordings` pour enregistrements vidéo (futur)
  - Table `exports` pour historique des exports
- Index composés pour performances:
  - Index sur username, timestamp, session_id
  - Index pour recherche full-text
  - Index pour requêtes temporelles
- Relations optimisées avec contraintes de clés étrangères

#### Infrastructure

- Docker Compose pour orchestration complète
- Configuration Nginx avec:
  - Reverse proxy pour frontend et backend
  - Support WebSocket
  - Rate limiting configurable
  - Headers de sécurité
- Redis pour cache et Celery (futur)
- PostgreSQL 16 avec optimisations
- Volumes Docker persistants pour:
  - Base de données
  - Enregistrements
  - Exports

#### Scripts & Utilitaires

- Script `start.sh` pour démarrage automatique
- Script `backup.sh` pour sauvegardes complètes
- Script `restore.sh` pour restauration
- Configuration `.env.example` avec toutes les variables
- `.gitignore` complet pour Python, Node, Docker

#### Documentation

- README.md complet avec:
  - Description détaillée des fonctionnalités
  - Guide d'installation pas à pas
  - Guide d'utilisation
  - Documentation de l'architecture
  - Commandes Docker utiles
  - Section dépannage
  - API endpoints
  - Mesures de sécurité
  - Avertissements légaux
- QUICKSTART.md pour démarrage rapide
- STRUCTURE.md pour architecture détaillée
- TODO.md avec roadmap détaillée
- CHANGELOG.md (ce fichier)

### 🔒 Sécurité

- Rate limiting sur toutes les routes API
- Headers de sécurité HTTP configurés
- Ports non-standards pour éviter scans automatisés
- Variables d'environnement pour secrets
- Isolation réseau Docker
- Validation des inputs avec Pydantic
- Protection contre injections SQL (SQLAlchemy)

### 🏗️ Architecture

- Architecture microservices avec Docker
- Séparation frontend/backend claire
- WebSocket pour communication temps réel
- PostgreSQL pour stockage persistant
- Redis pour cache et jobs asynchrones
- Nginx comme point d'entrée unique
- Scalable et modulaire

### 📦 Dépendances

#### Backend

- FastAPI 0.109.0
- uvicorn 0.27.0
- SQLAlchemy 2.0.25
- asyncpg 0.29.0
- TikTokLive 5.0.10
- pydantic 2.5.3
- python-jose 3.3.0
- Redis 5.0.1

#### Frontend

- Vue.js 3.4.15
- Vite 5.0.11
- Tailwind CSS 3.4.1
- Axios 1.6.5
- Pinia 2.1.7
- Vue Router 4.2.5
- Heroicons 2.1.1
- date-fns 3.2.0

### 🎨 Design

- Interface sombre moderne
- Composants réutilisables
- Animations fluides
- Design responsive (desktop)
- Icônes Heroicons
- Palette de couleurs cohérente

### ⚡ Performances

- Buffer de messages pour optimisation DB
- Index database pour requêtes rapides
- WebSocket pour communication efficace
- Pagination pour grandes datasets
- Lazy loading des données
- Cache Redis (préparé)

### 🧪 Tests

- Structure de tests préparée
- Endpoints de health check
- Validation des inputs
- Gestion des erreurs

### 📝 Notes de Version

- Version initiale stable
- Toutes les fonctionnalités core implémentées
- Prêt pour production en environnement contrôlé
- Monitoring de TikTok fonctionnel
- Export de données complet
- Interface utilisateur intuitive

### ⚠️ Limitations Connues

- Pas d'enregistrement vidéo (prévu v1.1)
- Interface non responsive mobile
- Pas d'authentification utilisateurs
- Pas de tests automatisés
- Pas de CI/CD
- WebSocket peut se déconnecter après longue inactivité

### 🔄 Migrations

- Aucune migration nécessaire (première version)

### 🎯 Prochaines Étapes

Voir [TODO.md](TODO.md) pour la roadmap complète.

---

## [Unreleased]

### 🚧 En Cours

- Enregistrement vidéo avec ffmpeg
- Graphiques de statistiques
- Tests automatisés
- Documentation API OpenAPI

---

## Format du Changelog

- **Ajouté** pour les nouvelles fonctionnalités
- **Modifié** pour les changements dans les fonctionnalités existantes
- **Déprécié** pour les fonctionnalités bientôt supprimées
- **Supprimé** pour les fonctionnalités supprimées
- **Corrigé** pour les corrections de bugs
- **Sécurité** pour les vulnérabilités corrigées

[1.0.0]: https://github.com/Ch4rC0M1n0U/TikTokRevenge/releases/tag/v1.0.0
[Unreleased]: https://github.com/Ch4rC0M1n0U/TikTokRevenge/compare/v1.0.0...HEAD
