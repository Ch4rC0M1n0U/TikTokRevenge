#!/bin/bash

# Script d'installation et de démarrage de TikTok OSINT
# Usage: ./start.sh

set -e

echo "🚀 TikTok OSINT - Installation et démarrage"
echo "==========================================="
echo ""

# Vérification des prérequis
echo "📋 Vérification des prérequis..."

if ! command -v docker &> /dev/null; then
    echo "❌ Docker n'est pas installé. Installez Docker d'abord."
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose n'est pas installé. Installez Docker Compose d'abord."
    exit 1
fi

echo "✅ Docker et Docker Compose sont installés"
echo ""

# Vérification du fichier .env
if [ ! -f .env ]; then
    echo "📝 Création du fichier .env..."
    cp .env.example .env
    echo "⚠️  IMPORTANT: Éditez le fichier .env et configurez vos variables"
    echo "   Particulièrement:"
    echo "   - TS_AUTHKEY (clé Tailscale)"
    echo "   - POSTGRES_PASSWORD"
    echo "   - SECRET_KEY"
    echo ""
    read -p "Appuyez sur Entrée après avoir configuré .env..."
fi

echo "✅ Fichier .env présent"
echo ""

# Vérification des ports
echo "🔍 Vérification de la disponibilité des ports..."
PORTS=(3456 8765 5433 6380)
for PORT in "${PORTS[@]}"; do
    if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1; then
        echo "⚠️  Port $PORT déjà utilisé"
        read -p "Continuer quand même? (y/n) " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi
done
echo "✅ Ports disponibles"
echo ""

# Arrêt des services existants
echo "🛑 Arrêt des services existants..."
docker-compose down 2>/dev/null || true
echo ""

# Construction des images
echo "🏗️  Construction des images Docker..."
docker-compose build --no-cache
echo "✅ Images construites"
echo ""

# Démarrage des services
echo "🚀 Démarrage des services..."
docker-compose up -d
echo ""

# Attente du démarrage
echo "⏳ Attente du démarrage des services..."
sleep 10

# Vérification du statut
echo "📊 Statut des services:"
docker-compose ps
echo ""

# Test de santé
echo "🏥 Vérification de la santé des services..."

# PostgreSQL
if docker-compose exec -T postgres pg_isready -U tiktok_osint > /dev/null 2>&1; then
    echo "✅ PostgreSQL: OK"
else
    echo "❌ PostgreSQL: Erreur"
fi

# Redis
if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
    echo "✅ Redis: OK"
else
    echo "❌ Redis: Erreur"
fi

# Backend
if curl -s http://localhost:8765/health > /dev/null 2>&1; then
    echo "✅ Backend: OK"
else
    echo "⚠️  Backend: En cours de démarrage..."
fi

# Frontend
if curl -s http://localhost:3456 > /dev/null 2>&1; then
    echo "✅ Frontend: OK"
else
    echo "⚠️  Frontend: En cours de démarrage..."
fi

echo ""
echo "==========================================="
echo "✨ Installation terminée!"
echo ""
echo "📱 Accédez à l'application:"
echo "   http://100.64.0.2 (via Tailscale)"
echo "   ou http://localhost:3456 (local)"
echo ""
echo "📚 Commandes utiles:"
echo "   docker-compose logs -f        # Voir les logs"
echo "   docker-compose restart        # Redémarrer"
echo "   docker-compose down           # Arrêter"
echo "   docker-compose ps             # Statut"
echo ""
echo "⚠️  N'oubliez pas de configurer Tailscale!"
echo "==========================================="
