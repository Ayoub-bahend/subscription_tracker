# Infrastructure Terraform - SubTracker

Cette infrastructure Terraform provisionne les ressources AWS nécessaires pour déployer SubTracker.

## Architecture

- **VPC** avec subnets publics et privés sur 2 AZs
- **EKS Cluster** pour orchestrer les conteneurs Kubernetes
- **ECR Repositories** pour stocker les images Docker
- **Security Groups** configurés selon les bonnes pratiques

## ⚠️ Configuration Free Tier AWS

Cette configuration est optimisée pour le **Free Tier AWS** :
- Node group EKS : 1 instance `t3.small`
- Réduire les coûts au minimum

**Note** : EKS n'est pas inclus dans le free tier. Pour économiser, vous pouvez :
- Utiliser ECS Fargate au lieu d'EKS (gratuit jusqu'à un certain usage)
- Ou déployer directement sur EC2 avec Docker Compose

## Prérequis

- AWS CLI configuré avec des credentials valides
- Terraform >= 1.5.0
- Permissions AWS suffisantes pour créer VPC, EKS, ECR

## Utilisation

### Initialisation

```bash
cd terraform
terraform init
```

### Planification

```bash
terraform plan
```

### Déploiement

```bash
terraform apply
```

### Destruction

```bash
terraform destroy
```

## Variables

Les variables sont définies dans `variables.tf`. Vous pouvez les surcharger via :
- Fichier `terraform.tfvars`
- Variables d'environnement `TF_VAR_*`
- Ligne de commande `-var "key=value"`

### Variables principales

- `aws_region` : Région AWS (défaut: `eu-west-3`)
- `environment` : Environnement (dev, staging, prod)
- `project_name` : Nom du projet (défaut: `subtracker`)
- `vpc_cidr` : CIDR du VPC (défaut: `10.0.0.0/16`)
- `eks_node_group_size` : Nombre de nodes EKS (défaut: `1` pour free tier)

### Exemple terraform.tfvars

```hcl
aws_region        = "eu-west-3"
environment       = "dev"
project_name      = "subtracker"
eks_node_group_size = 1
```

## Modules

- `modules/vpc` : VPC, subnets, NAT Gateway, Security Groups
- `modules/eks` : Cluster EKS et node groups
- `modules/ecr` : Repositories ECR avec lifecycle policies

## Outputs

Après le déploiement, les outputs sont disponibles via `terraform output` :
- `vpc_id` : ID du VPC créé
- `eks_cluster_endpoint` : Endpoint du cluster EKS
- `eks_cluster_name` : Nom du cluster
- `ecr_repository_urls` : URLs des repositories ECR

## Coûts Estimés (Free Tier)

- **ECR** : Gratuit (500 MB/mois)
- **EKS** : ~$0.10/heure (cluster) + ~$0.015/heure (node t3.small) = ~$18/mois
- **VPC** : Gratuit
- **NAT Gateway** : ~$0.045/heure + trafic = ~$32/mois + trafic

**Total estimé** : ~$50-60/mois (hors free tier)

Pour réduire les coûts :
- Supprimer le NAT Gateway et utiliser seulement des subnets publics (moins sécurisé)
- Utiliser ECS Fargate au lieu d'EKS
- Utiliser un seul AZ au lieu de deux

## Bonnes Pratiques

- ✅ Utilisation de modules pour réutilisabilité
- ✅ Variables pour éviter le hardcoding
- ✅ Tags sur toutes les ressources pour traçabilité
- ✅ Security groups restrictifs
- ✅ Outputs pour récupérer les informations importantes
