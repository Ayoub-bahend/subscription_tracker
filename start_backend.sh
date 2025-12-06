#!/bin/bash
# Script pour démarrer le backend FastAPI

cd "$(dirname "$0")"
cd app/backend

# Activer l'environnement virtuel si présent
if [ -d "venv" ]; then
    source venv/bin/activate
fi

# Installer les dépendances si nécessaire
if [ ! -d "venv" ]; then
    echo "Création de l'environnement virtuel..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
fi

# Démarrer le serveur
echo "Démarrage du serveur FastAPI sur http://localhost:8000"
python main.py

