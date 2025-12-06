# SubTracker - Suivi d'Abonnements avec Coût par Utilisation

SubTracker est une application web moderne qui permet de suivre vos abonnements numériques et de calculer leur **Coût par Utilisation (CPU)** pour vous aider à prendre des décisions éclairées sur vos dépenses.

> 📐 **Décisions architecturales** : Consultez [ARCHITECTURE_DECISIONS.md](ARCHITECTURE_DECISIONS.md) pour une justification détaillée de tous les choix techniques du projet.

## 🎯 Fonctionnalités

- **Fenêtre 1 - Gestionnaire** : Ajoutez et gérez vos abonnements (Netflix, Spotify, ChatGPT, Salle de sport, etc.)
- **Fenêtre 2 - Quick Tracker** : Interface rapide pour enregistrer vos utilisations en un clic
- **Fenêtre 3 - Dashboard Analytique** : Visualisez vos données avec des graphiques et des statistiques

## 🏗️ Architecture

- **Backend** : FastAPI + SQLModel + SQLite
- **Frontend** : React + Vite + Chart.js
- **Script Automatique** : Renouvellement mensuel des compteurs

## 🐳 Installation avec Docker (Recommandé)

### Démarrage Rapide

```bash
docker-compose up -d
```

L'application sera accessible sur :
- **Frontend** : http://localhost
- **Backend API** : http://localhost:8000
- **Documentation API** : http://localhost:8000/docs

Consultez [DOCKER.md](DOCKER.md) pour plus de détails sur l'utilisation de Docker.

## 📦 Installation Manuelle

### Backend

```bash
cd app/backend
pip install -r requirements.txt
python main.py
```

Le serveur API sera accessible sur `http://localhost:8000`

### Frontend

```bash
cd app/frontend
npm install
npm run dev
```

Le frontend sera accessible sur `http://localhost:5173`

## 🔄 Script de Renouvellement Automatique

Pour automatiser le renouvellement mensuel des compteurs, configurez un cron job :

```bash
# Exécuter chaque jour à 2h du matin
0 2 * * * cd /home/ayoub/Documents/subscription_tracker && python backend/renewal_script.py
```

Ou manuellement :

```bash
python backend/renewal_script.py
```

## 📊 Utilisation

1. **Ajouter un abonnement** : Allez dans "Gestionnaire" et remplissez le formulaire
2. **Enregistrer une utilisation** : Allez dans "Quick Tracker" et cliquez sur le service utilisé
3. **Analyser vos données** : Consultez le "Dashboard" pour voir vos statistiques et identifier les abonnements rentables ou gaspillés

## 🎨 Fonctionnalités Clés

- Calcul automatique du Coût par Utilisation
- Visualisation graphique (Baromètre de Rentabilité)
- Top 3 des services les plus rentables
- Top 3 des services gaspillés (gaspillage d'argent)
- Interface responsive et moderne
- Feedback visuel immédiat lors de l'enregistrement d'utilisation

## 📝 API Endpoints

- `POST /subscriptions` : Créer un abonnement
- `GET /subscriptions` : Lister tous les abonnements
- `POST /subscriptions/{id}/increment` : Incrémenter le compteur d'utilisation
- `DELETE /subscriptions/{id}` : Supprimer un abonnement
- `GET /dashboard` : Obtenir les données analytiques

## 🛠️ Technologies

- Python 3.8+
- FastAPI
- SQLModel
- React 18
- Vite
- Chart.js
- Pendulum (pour la gestion des dates)

## 🧪 Tests

Le projet inclut une suite complète de tests unitaires et d'intégration :

```bash
cd backend
pytest
```

Pour exécuter avec couverture de code :

```bash
pytest --cov=. --cov-report=html
```

Consultez [backend/README_TESTS.md](backend/README_TESTS.md) pour plus de détails sur les tests.

## 📄 Licence

Ce projet est un projet personnel pour le suivi d'abonnements.

