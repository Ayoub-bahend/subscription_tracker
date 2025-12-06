# Structure du Projet SubTracker

## Organisation

```
subscription_tracker/
├── app/                    # Code source de l'application
│   ├── backend/           # Backend FastAPI
│   │   ├── Dockerfile
│   │   ├── main.py
│   │   ├── models.py
│   │   ├── requirements.txt
│   │   └── tests/
│   └── frontend/          # Frontend React
│       ├── Dockerfile
│       ├── package.json
│       ├── nginx.conf
│       └── src/
│
├── terraform/             # Infrastructure as Code (Terraform)
│   ├── main.tf
│   ├── variables.tf
│   ├── outputs.tf
│   ├── modules/
│   │   ├── vpc/          # Module VPC
│   │   ├── eks/          # Module EKS
│   │   └── ecr/          # Module ECR
│   └── README.md
│
├── ansible/               # Configuration Management (Ansible)
│   ├── playbook.yml
│   ├── inventory.yml
│   ├── roles/
│   │   ├── common/       # Configuration de base
│   │   ├── docker/       # Installation Docker
│   │   └── security/     # Sécurisation
│   └── README.md
│
├── k8s/                   # Manifestes Kubernetes
│   ├── namespace.yaml
│   ├── backend-deployment.yaml
│   ├── backend-service.yaml
│   ├── backend-pvc.yaml
│   ├── frontend-deployment.yaml
│   ├── frontend-service.yaml
│   ├── ingress.yaml
│   └── README.md
│
├── .github/
│   └── workflows/
│       └── ci-cd.yml     # Pipeline CI/CD
│
├── docker-compose.yml     # Pour développement local
├── README.md
└── PROJECT_STRUCTURE.md
```

## Description des Répertoires

### `/app`
Code source de l'application :
- **backend/** : API FastAPI avec tests
- **frontend/** : Application React avec build optimisé

### `/terraform`
Infrastructure AWS provisionnée avec Terraform :
- **modules/vpc** : VPC, subnets, NAT Gateway
- **modules/eks** : Cluster Kubernetes managé
- **modules/ecr** : Repositories Docker

### `/ansible`
Configuration des serveurs avec Ansible :
- **roles/common** : Configuration système de base
- **roles/docker** : Installation Docker et outils
- **roles/security** : Hardening sécurité

### `/k8s`
Manifestes Kubernetes pour déployer l'application :
- Déployements avec replicas
- Services ClusterIP
- Ingress pour exposer l'application
- PVC pour persistance des données

### `/.github/workflows`
Pipeline CI/CD automatisé :
- Linting (Python, JS, Terraform, Dockerfile)
- Tests automatisés
- Build et push des images Docker
- Déploiement automatique sur K8s

## Workflow de Déploiement

1. **Infrastructure** : Terraform crée VPC, EKS, ECR
2. **Configuration** : Ansible configure les serveurs
3. **Build** : Pipeline CI/CD build et push les images
4. **Déploiement** : Kubernetes déploie l'application

## Bonnes Pratiques Appliquées

- ✅ Séparation des préoccupations (app/infra/config/deploy)
- ✅ Infrastructure as Code avec Terraform
- ✅ Configuration management avec Ansible
- ✅ Containerisation avec Docker multi-stage
- ✅ Orchestration avec Kubernetes
- ✅ CI/CD automatisé avec GitHub Actions
- ✅ Linting et tests automatiques
- ✅ Utilisation de tags Git (SHA) pour les images
- ✅ Sécurité (non-root, security groups, fail2ban)

