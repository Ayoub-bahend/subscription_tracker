# 🐳 Guide Docker - SubTracker

Ce guide explique comment utiliser Docker et Docker Compose pour lancer l'application SubTracker.

## 📋 Prérequis

- Docker installé (version 20.10+)
- Docker Compose installé (version 2.0+)

Vérifiez l'installation :
```bash
docker --version
docker-compose --version
```

## 🚀 Démarrage Rapide

Lancez l'application en mode production avec des images optimisées :

```bash
docker-compose up -d
```

L'application sera accessible sur :
- **Frontend** : http://localhost
- **Backend API** : http://localhost:8000
- **Documentation API** : http://localhost:8000/docs

## 📦 Services Docker

### Backend (FastAPI)
- **Port** : 8000
- **Image** : Python 3.11-slim
- **Volume** : `/app/data` pour la persistance de la base de données

### Frontend (React + Nginx)
- **Port** : 80
- **Image** : Node 18 (build) + Nginx Alpine (production)
- **Proxy** : Les requêtes vers `/subscriptions`, `/dashboard`, `/docs` sont proxifiées vers le backend

## 🛠️ Commandes Utiles

### Construire les images
```bash
docker-compose build
```

### Démarrer les conteneurs
```bash
docker-compose up -d
```

### Voir les logs
```bash
docker-compose logs -f
# Ou pour un service spécifique
docker-compose logs -f backend
docker-compose logs -f frontend
```

### Arrêter les conteneurs
```bash
docker-compose down
```

### Arrêter et supprimer les volumes (⚠️ Supprime les données)
```bash
docker-compose down -v
```

### Reconstruire les images
```bash
docker-compose build --no-cache
docker-compose up -d
```

### Accéder au shell d'un conteneur
```bash
docker-compose exec backend bash
docker-compose exec frontend sh
```

## 🔄 Script de Renouvellement dans Docker

Pour exécuter le script de renouvellement automatique dans Docker :

```bash
docker-compose exec backend python renewal_script.py
```

Ou pour l'automatiser avec un cron dans le conteneur :

```bash
docker-compose exec backend sh -c "echo '0 2 * * * python /app/renewal_script.py' | crontab -"
```

Note: Le script de renouvellement se trouve dans `app/backend/renewal_script.py`

## 📊 Volumes et Persistance

Les données sont stockées dans un volume Docker nommé `backend-db` :
- **Emplacement** : `/app/data/subscriptions.db` dans le conteneur
- **Persistance** : Les données sont conservées même si les conteneurs sont supprimés

Pour voir les volumes :
```bash
docker volume ls
docker volume inspect subtracker_backend-db
```

## 🐛 Dépannage

### Les conteneurs ne démarrent pas
```bash
# Vérifier les logs
docker-compose logs

# Vérifier l'état des conteneurs
docker-compose ps
```

### Erreur de port déjà utilisé
Si le port 80 ou 8000 est déjà utilisé, modifiez les ports dans `docker-compose.yml` :
```yaml
ports:
  - "8080:80"  # Au lieu de "80:80"
```

### Reconstruire après modification du code
```bash
docker-compose up -d --build
```

### Le frontend n'arrive pas à contacter le backend
- Vérifiez que les deux services sont sur le même réseau Docker
- Les requêtes API sont automatiquement proxifiées par nginx vers le backend

### Réinitialiser complètement
```bash
docker-compose down -v
docker-compose build --no-cache
docker-compose up -d
```

## 🌐 Configuration Réseau

Les services communiquent via un réseau Docker privé `subtracker-network`. Le frontend accède au backend via le nom du service (`backend`).

## 📝 Notes

- En production, le frontend est servi par Nginx avec compression gzip et cache
- Les variables d'environnement sont définies dans les fichiers `docker-compose.yml`
- La base de données SQLite est persistée dans un volume Docker
- Le backend expose automatiquement la documentation Swagger sur `/docs`

