# Manifestes Kubernetes - SubTracker

Ce répertoire contient les manifestes Kubernetes pour déployer SubTracker sur un cluster EKS.

## Structure

```
k8s/
├── namespace.yaml              # Namespace pour isoler les ressources
├── backend-deployment.yaml     # Déploiement du backend
├── backend-service.yaml        # Service pour le backend
├── backend-pvc.yaml            # PVC pour persister les données
├── frontend-deployment.yaml    # Déploiement du frontend
├── frontend-service.yaml       # Service pour le frontend
└── ingress.yaml                # Ingress pour exposer l'application
```

## Prérequis

- Cluster Kubernetes (EKS) configuré
- `kubectl` configuré pour se connecter au cluster
- Images Docker poussées dans ECR
- Ingress Controller installé (ex: nginx-ingress)
- Cert-manager installé (pour les certificats TLS)

## Déploiement

### 1. Créer le namespace

```bash
kubectl apply -f namespace.yaml
```

### 2. Remplacer les placeholders

Avant de déployer, remplacer dans les fichiers :
- `<AWS_ACCOUNT_ID>` : Votre ID de compte AWS
- `<REGION>` : Votre région AWS (ex: eu-west-1)
- `<IMAGE_TAG>` : Tag de l'image (utiliser le SHA du commit Git)

### 3. Déployer le backend

```bash
kubectl apply -f backend-pvc.yaml
kubectl apply -f backend-deployment.yaml
kubectl apply -f backend-service.yaml
```

### 4. Déployer le frontend

```bash
kubectl apply -f frontend-deployment.yaml
kubectl apply -f frontend-service.yaml
```

### 5. Déployer l'ingress

```bash
kubectl apply -f ingress.yaml
```

### Déploiement complet

```bash
kubectl apply -f .
```

## Vérification

```bash
# Vérifier les pods
kubectl get pods -n subtracker

# Vérifier les services
kubectl get services -n subtracker

# Vérifier l'ingress
kubectl get ingress -n subtracker

# Voir les logs
kubectl logs -f deployment/subtracker-backend -n subtracker
kubectl logs -f deployment/subtracker-frontend -n subtracker
```

## Bonnes Pratiques

- ✅ Utilisation de labels et selectors
- ✅ Resources requests et limits définies
- ✅ Health checks (liveness et readiness probes)
- ✅ Security context (runAsNonRoot)
- ✅ Namespace pour isoler les ressources
- ✅ PVC pour persister les données
- ✅ Replicas pour haute disponibilité

## Rolling Update

Pour mettre à jour l'application :

```bash
# Mettre à jour l'image
kubectl set image deployment/subtracker-backend backend=<NEW_IMAGE> -n subtracker
kubectl set image deployment/subtracker-frontend frontend=<NEW_IMAGE> -n subtracker

# Vérifier le déploiement
kubectl rollout status deployment/subtracker-backend -n subtracker
```

## Rollback

En cas de problème :

```bash
kubectl rollout undo deployment/subtracker-backend -n subtracker
kubectl rollout undo deployment/subtracker-frontend -n subtracker
```

