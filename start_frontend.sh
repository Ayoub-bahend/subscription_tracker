#!/bin/bash
# Script pour démarrer le frontend React

cd "$(dirname "$0")"
cd app/frontend

# Vérifier si node_modules existe
if [ ! -d "node_modules" ]; then
    echo "Installation des dépendances..."
    npm install
fi

# Démarrer le serveur de développement
echo "Démarrage du serveur de développement sur http://localhost:5173"
npm run dev

