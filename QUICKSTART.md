# 🚀 Guide de Démarrage Rapide

## Installation Rapide

### 1. Installation du Backend

```bash
cd app/backend
python3 -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Installation du Frontend

```bash
cd app/frontend
npm install
```

## 🎯 Démarrage

### Option 1 : Scripts Automatiques (Recommandé)

Dans deux terminaux séparés :

**Terminal 1 - Backend :**
```bash
./start_backend.sh
```

**Terminal 2 - Frontend :**
```bash
./start_frontend.sh
```

### Option 2 : Démarrage Manuel

**Terminal 1 - Backend :**
```bash
cd app/backend
python main.py
```

**Terminal 2 - Frontend :**
```bash
cd app/frontend
npm run dev
```

## 📱 Accès à l'Application

- **Frontend** : http://localhost:5173
- **Backend API** : http://localhost:8000
- **Documentation API** : http://localhost:8000/docs

## ✅ Vérification

1. Ouvrez votre navigateur sur http://localhost:5173
2. Vous devriez voir l'interface SubTracker avec 3 onglets
3. Allez dans "Gestionnaire" et ajoutez votre premier abonnement
4. Testez le "Quick Tracker" en cliquant sur l'abonnement
5. Consultez le "Dashboard" pour voir les statistiques

## 🔄 Configuration du Renouvellement Automatique

Pour que les compteurs se réinitialisent automatiquement chaque mois, configurez un cron job :

```bash
crontab -e
```

Ajoutez cette ligne (ajustez le chemin) :

```
0 2 * * * cd /home/ayoub/Documents/subscription_tracker && /usr/bin/python3 backend/renewal_script.py
```

Cela exécutera le script de renouvellement tous les jours à 2h du matin.

## 🆘 Dépannage

### Le backend ne démarre pas
- Vérifiez que Python 3.8+ est installé
- Vérifiez que toutes les dépendances sont installées : `pip install -r requirements.txt`

### Le frontend ne se connecte pas au backend
- Vérifiez que le backend est bien lancé sur le port 8000
- Vérifiez les CORS dans `backend/main.py` si vous utilisez un port différent

### Erreur de base de données
- La base de données SQLite sera créée automatiquement au premier démarrage
- Si besoin, supprimez `backend/subscriptions.db` pour réinitialiser

