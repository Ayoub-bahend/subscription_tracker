# Infrastructure Terraform - SubTracker

Cette infrastructure Terraform provisionne les ressources AWS nécessaires pour déployer SubTracker.

## Architecture

- **VPC** avec subnets publics et privés sur 2 AZs
- **EKS Cluster** pour orchestrer les conteneurs Kubernetes
- **ECR Repositories** pour stocker les images Docker
- **Security Groups** configurés selon les bonnes pratiques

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

- `aws_region` : Région AWS (défaut: `eu-west-1`)
- `environment` : Environnement (dev, staging, prod)
- `project_name` : Nom du projet (défaut: `subtracker`)
- `vpc_cidr` : CIDR du VPC (défaut: `10.0.0.0/16`)
- `eks_node_group_size` : Nombre de nodes EKS (défaut: `2`)

### Exemple terraform.tfvars

```hcl
aws_region        = "eu-west-1"
environment       = "dev"
project_name      = "subtracker"
eks_node_group_size = 2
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

## Bonnes Pratiques

- ✅ Utilisation de modules pour réutilisabilité
- ✅ Variables pour éviter le hardcoding
- ✅ Tags sur toutes les ressources pour traçabilité
- ✅ Security groups restrictifs
- ✅ Outputs pour récupérer les informations importantes

