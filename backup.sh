#!/bin/bash

# Script de sauvegarde pour TikTok OSINT
# Usage: ./backup.sh [destination]

set -e

BACKUP_DIR="${1:-./backups}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
BACKUP_NAME="tiktok_osint_backup_$TIMESTAMP"

echo "💾 TikTok OSINT - Sauvegarde"
echo "============================"
echo ""

# Création du répertoire de sauvegarde
mkdir -p "$BACKUP_DIR/$BACKUP_NAME"

echo "📂 Sauvegarde dans: $BACKUP_DIR/$BACKUP_NAME"
echo ""

# Sauvegarde de la base de données
echo "🗄️  Sauvegarde de PostgreSQL..."
docker-compose exec -T postgres pg_dump -U tiktok_osint tiktok_osint \
    > "$BACKUP_DIR/$BACKUP_NAME/database.sql"
echo "✅ Base de données sauvegardée"

# Sauvegarde des enregistrements (si existants)
if [ -d "./data/recordings" ]; then
    echo "📹 Sauvegarde des enregistrements..."
    cp -r ./data/recordings "$BACKUP_DIR/$BACKUP_NAME/"
    echo "✅ Enregistrements sauvegardés"
fi

# Sauvegarde des exports
if [ -d "./data/exports" ]; then
    echo "📦 Sauvegarde des exports..."
    cp -r ./data/exports "$BACKUP_DIR/$BACKUP_NAME/"
    echo "✅ Exports sauvegardés"
fi

# Sauvegarde du fichier .env
if [ -f ".env" ]; then
    echo "⚙️  Sauvegarde de la configuration..."
    cp .env "$BACKUP_DIR/$BACKUP_NAME/"
    echo "✅ Configuration sauvegardée"
fi

# Compression
echo "🗜️  Compression de la sauvegarde..."
cd "$BACKUP_DIR"
tar -czf "$BACKUP_NAME.tar.gz" "$BACKUP_NAME"
rm -rf "$BACKUP_NAME"
cd - > /dev/null

BACKUP_SIZE=$(du -h "$BACKUP_DIR/$BACKUP_NAME.tar.gz" | cut -f1)

echo ""
echo "============================"
echo "✅ Sauvegarde terminée!"
echo ""
echo "📁 Fichier: $BACKUP_DIR/$BACKUP_NAME.tar.gz"
echo "📊 Taille: $BACKUP_SIZE"
echo ""
echo "Pour restaurer:"
echo "  ./restore.sh $BACKUP_DIR/$BACKUP_NAME.tar.gz"
echo "============================"
