#!/bin/bash

# Script de restauration pour TikTok OSINT
# Usage: ./restore.sh [backup_file.tar.gz]

set -e

if [ -z "$1" ]; then
    echo "❌ Usage: ./restore.sh [backup_file.tar.gz]"
    exit 1
fi

BACKUP_FILE="$1"

if [ ! -f "$BACKUP_FILE" ]; then
    echo "❌ Fichier de sauvegarde non trouvé: $BACKUP_FILE"
    exit 1
fi

echo "🔄 TikTok OSINT - Restauration"
echo "=============================="
echo ""

read -p "⚠️  Cette opération va écraser les données actuelles. Continuer? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "Annulé."
    exit 1
fi

# Décompression
echo "📦 Décompression de la sauvegarde..."
TEMP_DIR=$(mktemp -d)
tar -xzf "$BACKUP_FILE" -C "$TEMP_DIR"
BACKUP_DIR=$(ls -d "$TEMP_DIR"/*/ | head -1)
echo "✅ Sauvegarde décompressée"
echo ""

# Arrêt des services
echo "🛑 Arrêt des services..."
docker-compose down
echo ""

# Restauration de la base de données
if [ -f "$BACKUP_DIR/database.sql" ]; then
    echo "🗄️  Restauration de PostgreSQL..."
    docker-compose up -d postgres
    sleep 5
    docker-compose exec -T postgres psql -U tiktok_osint -d tiktok_osint < "$BACKUP_DIR/database.sql"
    echo "✅ Base de données restaurée"
fi

# Restauration des enregistrements
if [ -d "$BACKUP_DIR/recordings" ]; then
    echo "📹 Restauration des enregistrements..."
    rm -rf ./data/recordings
    cp -r "$BACKUP_DIR/recordings" ./data/
    echo "✅ Enregistrements restaurés"
fi

# Restauration des exports
if [ -d "$BACKUP_DIR/exports" ]; then
    echo "📦 Restauration des exports..."
    rm -rf ./data/exports
    cp -r "$BACKUP_DIR/exports" ./data/
    echo "✅ Exports restaurés"
fi

# Restauration de la configuration
if [ -f "$BACKUP_DIR/.env" ]; then
    echo "⚙️  Restauration de la configuration..."
    read -p "Écraser le fichier .env actuel? (y/n) " -n 1 -r
    echo
    if [[ $REPLY =~ ^[Yy]$ ]]; then
        cp "$BACKUP_DIR/.env" .env
        echo "✅ Configuration restaurée"
    else
        echo "⏭️  Configuration ignorée"
    fi
fi

# Nettoyage
rm -rf "$TEMP_DIR"

# Redémarrage des services
echo ""
echo "🚀 Redémarrage des services..."
docker-compose up -d
echo ""

echo "=============================="
echo "✅ Restauration terminée!"
echo ""
echo "Les services redémarrent..."
echo "Vérifiez les logs: docker-compose logs -f"
echo "=============================="
