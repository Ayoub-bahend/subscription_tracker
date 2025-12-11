#!/bin/bash

# Arrêter le script en cas d'erreur
set -e

echo "⚠️  ATTENTION : Démarrage de la destruction complète de l'infrastructure..."
echo "    Cela va supprimer EKS, ECR, VPC et toutes les ressources associées."
read -p "    Es-tu sûr de vouloir continuer ? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]
then
    echo "Annulation."
    exit 1
fi

# 1. Initialisation pour être sûr d'avoir le dernier état (Backend S3)
echo "🔄 1/4 - Initialisation de Terraform..."
terraform init

# 2. Nettoyage préventif des Load Balancers Kubernetes (CRITIQUE)
# Si ton cluster a créé des Load Balancers (via des Services K8s), Terraform ne les voit pas.
# Ils bloquent la suppression du VPC. On tente de les nettoyer.
echo "🧹 2/4 - Tentative de nettoyage des services Kubernetes (Load Balancers)..."

# On configure kubectl pour parler au cluster (si le cluster existe encore)
REGION="eu-west-3"
CLUSTER_NAME=$(terraform output -raw eks_cluster_name 2>/dev/null || echo "")

if [ ! -z "$CLUSTER_NAME" ]; then
    echo "    Connexion au cluster $CLUSTER_NAME..."
    aws eks update-kubeconfig --region $REGION --name $CLUSTER_NAME
    
    echo "    Suppression des services de type LoadBalancer..."
    # Cette commande supprime tous les services dans tous les namespaces pour libérer les ELB AWS
    kubectl get svc --all-namespaces --no-headers | awk '$4 == "LoadBalancer" {print "kubectl delete svc " $2 " -n " $1}' | sh || true
    echo "    Nettoyage K8s terminé (ou ignoré si échec)."
else
    echo "    Impossible de récupérer le nom du cluster via Terraform, passage à l'étape suivante."
fi

# 3. Destruction de l'infrastructure via Terraform
echo "💥 3/4 - Lancement de terraform destroy..."
# -auto-approve évite de devoir retaper "yes"
terraform destroy -auto-approve

echo "✅ 4/4 - Destruction terminée avec succès."