# 🚀 Guide de Démarrage Rapide

## Installation en 5 minutes

### 1️⃣ Configuration initiale

```bash
# Copier le fichier d'environnement
cp .env.example .env

# Éditer le fichier .env
nano .env
```

**Modifiez ces variables obligatoires:**

```env
# Sécurité (générez des valeurs aléatoires)
POSTGRES_PASSWORD=changez_moi_avec_un_mot_de_passe_fort
SECRET_KEY=changez_moi_avec_une_cle_aleatoire_de_32_caracteres
```

### 2️⃣ Démarrage

```bash
# Option automatique (recommandé)
./start.sh

# OU manuellement
docker-compose up -d
```

### 3️⃣ Vérification

```bash
# Vérifier que tous les services sont UP
docker-compose ps

# Devrait afficher:
# - postgres    (healthy)
# - redis       (healthy)
# - backend     (Up)
# - frontend    (Up)
# - nginx       (Up)
```

### 4️⃣ Accès

**URL de l'application:**

```
http://localhost
```

**Frontend direct (développement):**

```
http://localhost:3456
```

---

## Utilisation Rapide

### Ajouter votre premier compte TikTok

1. Ouvrez l'interface web
2. Cliquez sur **"Ajouter un compte"**
3. Entrez: `khaby.lame` (ou tout autre username TikTok)
4. Cochez **"Démarrer la surveillance immédiatement"**
5. Cliquez sur **"Ajouter"**

### Voir un live en direct

1. Attendez qu'un compte surveillé démarre un live
2. Vous verrez une notification dans l'interface
3. Allez dans **"Sessions Live"**
4. Cliquez sur la session en cours
5. Le chat s'affiche en temps réel ! 🎉

### Rechercher dans l'historique

1. Allez dans **"Recherche"**
2. Tapez un mot-clé (ex: "hello")
3. Sélectionnez les filtres souhaités
4. Cliquez sur **"Rechercher"**

### Exporter les données

1. Allez dans **"Exports"**
2. Cliquez sur **"Nouvel export"**
3. Choisissez **"Export complet"**
4. Attendez la génération (quelques secondes)
5. Téléchargez le fichier JSON

---

## Commandes Essentielles

```bash
# Voir les logs en direct
docker-compose logs -f

# Redémarrer l'application
docker-compose restart

# Arrêter l'application
docker-compose down

# Sauvegarder les données
./backup.sh

# Restaurer les données
./restore.sh backup_file.tar.gz
```

---

## Résolution de Problèmes

### ❌ "Port already in use"

```bash
# Changer les ports dans .env
BACKEND_PORT=9876
FRONTEND_PORT=4567
```

### ❌ "Database connection error"

```bash
# Attendre que PostgreSQL soit prêt
docker-compose exec postgres pg_isready -U tiktok_osint

# Si erreur, recréer la DB
docker-compose down -v
docker-compose up -d
```

### ❌ "Frontend not loading"

```bash
# Voir les logs
docker-compose logs frontend

# Reconstruire
docker-compose build --no-cache frontend
docker-compose up -d frontend
```

---

## Structure des Données Exportées

```json
{
  "export_info": {
    "type": "full",
    "generated_at": "2026-01-22T10:30:00Z",
    "format": "json"
  },
  "sessions": [
    {
      "session_info": {
        "id": 1,
        "title": "Live TikTok",
        "started_at": "2026-01-22T09:00:00Z",
        "ended_at": "2026-01-22T10:00:00Z",
        "duration_seconds": 3600,
        "viewer_count_peak": 1500,
        "like_count": 25000,
        "total_messages": 1250
      },
      "account": {
        "username": "example_user",
        "display_name": "Example User",
        "user_id": "123456789"
      },
      "messages": [
        {
          "id": 1,
          "username": "viewer1",
          "user_id": "987654321",
          "message": "Hello!",
          "timestamp": "2026-01-22T09:00:15Z",
          "metadata": {
            "nickname": "Viewer One",
            "avatar": "https://...",
            "badges": ["subscriber"]
          }
        }
      ],
      "events": [
        {
          "id": 1,
          "type": "gift",
          "username": "viewer2",
          "timestamp": "2026-01-22T09:05:00Z",
          "data": {
            "gift_name": "Rose",
            "count": 5,
            "coins": 50
          }
        }
      ]
    }
  ]
}
```

---

## Sécurité Checklist

- [ ] ✅ Mot de passe PostgreSQL changé
- [ ] ✅ SECRET_KEY unique généré
- [ ] ✅ Backups automatiques configurés
- [ ] ✅ Logs surveillés régulièrement

---

## Prochaines Étapes

1. **Ajoutez plus de comptes** à surveiller
2. **Configurez des backups automatiques** avec cron
3. **Explorez l'API** pour intégrations custom
4. **Personnalisez l'interface** selon vos besoins
5. **Contribuez au projet** sur GitHub

---

## Support

- 📖 Lisez le [README.md](README.md) complet
- 🐛 Signalez les bugs sur [GitHub Issues](https://github.com/Ch4rC0M1n0U/TikTokRevenge/issues)
- 💬 Posez vos questions sur [GitHub Discussions](https://github.com/Ch4rC0M1n0U/TikTokRevenge/discussions)

---

**Bon monitoring! 🎥📊**
