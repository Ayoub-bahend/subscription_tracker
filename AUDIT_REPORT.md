# Audit DevOps – SubTracker

## 1. Justifier mes choix (Le « Pourquoi »)

### Terraform (VPC + EKS + ECR)
- **Reproductibilité & gouvernance** : chaque composant (« réseau », « cluster », « registry ») vit dans `terraform/modules/{vpc,eks,ecr}` avec variables explicites (`aws_region`, `eks_node_group_size`). Cette séparation force la documentation par le code et garantit qu’un `terraform apply` produit la même topologie d’une branche à l’autre.
- **Idempotence & DR** : la configuration du backend S3/DynamoDB est déjà posée en commentaire dans `terraform/main.tf`. On peut activer le state distant en production sans refonte, ce qui répond aux exigences DR (state verrouillé, historique des plans).
- **Observabilité intégrée** : `aws_eks_cluster.main` active `enabled_cluster_log_types` (API, scheduler, authenticator…). On institutionnalise ainsi l’audit du control plane dès la création du cluster, ce qui répond au pilier « documentation vivante ».

### Kubernetes sur EKS
- **Scalabilité contrôlée** : `k8s/backend-deployment.yaml` et `k8s/frontend-deployment.yaml` définissent `replicas: 2`, des `requests/limits` réalistes et des probes HTTP (`/docs`, `/`). Cela encode les SLO (délai d’init, périodicité) dans Git, ce qui connecte architecture et opérations.
- **Résilience & isolement** : le namespace `subtracker` + PVC `backend-data-pvc` + ingress TLS `cert-manager` démontrent une capacité à isoler l’application, gérer son stockage et exposer du HTTPS by design. Les `securityContext` `runAsNonRoot` généralisent le principe du moindre privilège côté runtime.

### Docker & Docker Compose
- **Chaîne de build optimisée** : les Dockerfiles multi‑stage (Python slim + Node18→Nginx) réduisent la surface d’attaque et accélèrent les déploiements. Les dépendances sont gelées via `requirements.txt` / `package-lock.json`, garantissant l’idempotence des images.
- **Parité environnementale** : `docker-compose.yml` raccorde backend, frontend et volume SQLite. On peut reproduire l’environnement d’intégration sans écrire un document manuel : la configuration réseau (`subtracker-network`), les ports, les volumes sont auto-documentés.

### Backend FastAPI + SQLModel + Script métier
- **Documentation automatique** : FastAPI + SQLModel génèrent une OpenAPI (`/docs`) et utilisent des modèles Pydantic (`SubscriptionCreate`, `DashboardData`). Chaque nouveau champ doit être typé et testé, ce qui protège la maintenabilité.
- **Automatisation du métier** : `renewal_script.py` exploite Pendulum et SQLModel pour reseter les compteurs. Ce script est invoquable par cron, par `docker exec` ou convertissable en `CronJob` K8s sans changer la logique.
- **Qualité prouvée** : `app/backend/tests/*` + `pytest --cov` (déjà dans la CI) fournissent des filets de sécurité pour les évolutions.

### Frontend React/Vite + Nginx
- **Expérience développeur** : Vite apporte HMR et builds ultra rapides, ce qui répond au pilier « rapidité d’itération ». Les assets sont ensuite servis par Nginx, plus léger et plus stable qu’un serveur Node.
- **Proxy intégré** : `nginx.conf` redirige `/subscriptions|/dashboard|/docs` vers `backend:8000`, ce qui évite un CORS complexe et garantit une expérience cohérente en local, en Compose et en K8s.

### Ansible (POC Bastion)
- **Roadmap sécurité codifiée** : les rôles `common`, `docker`, `security` préparent l’existence d’un control-plane externe (bastion) avec durcissement SSH, fail2ban, UFW et installation de l’outillage DevOps (Docker, kubectl, AWS CLI). Même si ce n’est pas activé aujourd’hui, la stratégie zéro-trust future est déjà décrite dans le code.

## 2. Challenger mon architecture (Le « Oui, mais… »)

| Débat | Constat | Analyse Consultant (POC/MVP) | Recommandation Prod |
| --- | --- | --- | --- |
| Base stateful sur pods répliqués | `k8s/backend-deployment.yaml` définit `replicas: 2` mais les deux pods partagent le PVC RWO `backend-data-pvc`. | On gagne un failover rapide si le pod actif crash, au prix d’un verrou exclusif sur la base : simple à maintenir et suffisant pour un MVP mono-utilisateur. | Externaliser l’état (PostgreSQL/RDS, DynamoDB, ou stockage managé) et déployer un sidecar de migration pour rendre le backend stateless, puis activer un HPA basé sur la latence `/docs`. |
| State Terraform local | Le backend S3/Dynamo est commenté dans `terraform/main.tf`, le `ci-cd.yml` n’exécute pas encore de `terraform plan`. | En phase d’exploration, garder le state local réduit les frictions IAM, surtout pour une équipe réduite. | Activer le backend S3 avec verrou DynamoDB, brancher `terraform fmt/validate/plan` dans la CI (jobs conditionnels) et exiger une approbation manuelle avant `apply` pour tracer chaque changement d’infra. |
| Secrets/config | `k8s/frontend-deployment.yaml` laisse `VITE_API_URL` vide et aucune `ConfigMap`/`Secret` n’est versionnée. | Les secrets n’existent pas encore (pas d’API tierces), ce qui permet d’aller vite tout en restant lisible. | Introduire AWS Secrets Manager/SSM + `kubectl create secret` (ou SealedSecrets), templatiser `nginx.conf` et `main.py` via `envFrom`, et exposer un endpoint `/healthz` dédié pour séparer liveness/readiness. |
| Réseau & coûts | Le module VPC crée une NAT Gateway par AZ et les node groups consomment subnets publics et privés (`concat(private, public)`). | Cela enlève les risques de connectivité (pull d’images, updates) et limite les tickets réseau lors de la phase de R&D. | Forcer les nœuds en subnets privés avec egress via un NAT unique (ou SSM Session Manager), ajouter des VPC Endpoints S3/ECR et chiffrer les flux inter-AZ pour limiter la facture et renforcer la posture Zero Trust. |
| Cron métier | `renewal_script.py` est pensé pour un cron host/compose. | Cette approche reste la plus simple si l’application tourne en local/Compose. | Convertir ce script en `CronJob` K8s ou en EventBridge Rule + Lambda pour centraliser l’exploitation et bénéficier des alertes natives (CloudWatch events). |

## 3. Parler « SRE » et « Opérations »

### Observabilité
- **Control plane** : activée par Terraform (`enabled_cluster_log_types`). Les logs API/audit/scheduler sont récupérables dans CloudWatch, ce qui couvre déjà la conformité.
- **Données applicatives** : à compléter par un DaemonSet `aws-for-fluent-bit` ou Loki pour centraliser les stdout des pods. Coupler FastAPI à `prometheus-fastapi-instrumentator` permettrait d’exposer `/metrics` (latence par endpoint, taux d’erreur) et d’alimenter Prometheus/AWS Managed Prometheus.
- **Tracing & profilage** : brancher OpenTelemetry (SDK Python + JS) et envoyer les traces vers AWS X-Ray ou Tempo pour suivre la chaîne « clic UI → API → SQLite ». Cela facilite le RCA en soutenance.

### FinOps / Green IT
- **Compute** : `eks_node_group_size = 2` sur `t3.medium` fixe un coût mensuel minimal. Pour maîtriser la dépense, activer Cluster Autoscaler/Karpenter et autoriser les instances Spot ou Fargate pour le frontend (stateless).
- **Réseau** : un NAT par AZ représente un coût fixe. En dev, un seul NAT ou un PrivateLink S3/ECR suffit. Compléter avec SSM Session Manager pour éviter les Elastic IP inutiles.
- **Observabilité des coûts** : intégrer Kubecost (ou AWS Cost Anomaly Detection) et propager les tags Terraform (`Project`, `Environment`) jusque dans K8s (`kubectl label namespace`), afin d’avoir un reporting FinOps précis. Automatiser l’arrêt des namespaces non critiques (cron `kubectl scale --replicas=0` la nuit) participe à la démarche Green IT.

## 4. Zoom sur la CI/CD GitHub Actions

Le workflow `.github/workflows/ci-cd.yml` pilote désormais six étapes chaînées :

1. **`lint` (qualité statique multi-langages)**  
   - Python : `pylint`, `flake8`, `black --check` exécutés dans `app/backend` avec `PYTHONPATH` défini.  
   - JavaScript : `npm ci` prépare le terrain pour les builds Vite (lint JS à ajouter via `eslint`).  
   - Terraform : `terraform fmt -check`, `tflint --init && tflint` assurent la conformité IaC.  
   - Docker : deux passes Hadolint sur les Dockerfiles backend/frontend.  
   → Ce job transforme les standards de code en qualité mesurable et bloque toute régression avant même d’exécuter des tests.

2. **`test` (validation fonctionnelle)**  
   - Backend : `pytest --cov=. --cov-report=xml` fournit la couverture pour Codecov (`coverage.xml` uploadé).  
   - Frontend : `npm ci` prépare l’environnement (ajouter `npm test` ou `vitest` serait le next step).  
   → Il garantit que la logique métier (calcul CPU, renouvellement) reste conforme.

3. **`infra` – Provisioning Terraform automatisé**  
   - Dépend de `lint` et `test`, s’exécute uniquement sur les `push`.  
   - Configure AWS (toujours via secrets, à migrer vers OIDC), initialise Terraform dans `./terraform`, exécute `terraform plan` puis `terraform apply` avec des variables dynamiques (`TF_VAR_environment` piloté par la branche, `TF_VAR_aws_region=eu-west-3`).  
   - C’est ici que VPC/EKS/ECR sont créés/maintenus, ce qui aligne l’infra sur la même pipeline que l’app.

5. **`build-and-push` (images Docker + ECR)**  
   - Déclenché uniquement sur `push` vers `main` après succès de `lint` et `test`.  
   - Authentification AWS via `aws-actions/configure-aws-credentials`, login ECR puis build/push backend & frontend avec double tag (`<sha>`, `latest`).  
   - Ce job concrétise l’idempotence : même SHA → mêmes images. On peut le renforcer en rendant les tags immuables et en ajoutant `trivy image` juste après le build.

5. **`deploy` (kubectl apply)**  
   - S’exécute après `build-and-push` sur `main`.  
   - Met à jour le kubeconfig (`aws eks update-kubeconfig --name subtracker-dev`), remplace les placeholders `<AWS_ACCOUNT_ID>`, `<REGION>`, `<IMAGE_TAG>` dans `k8s/*.yaml`, puis applique chaque manifeste et attend les rollouts.  
   - Ce job assure la cohérence entre l’image construite et le manifest déployé (tag = SHA du commit).  
   - Recommandations :  
     - Ajouter un `kubectl diff` avant `apply` pour visualiser les changements ;  
     - Injecter un `kubectl set image` plutôt qu’un `sed` global pour éviter la dérive de config ;  
     - Intégrer une étape `terraform plan` conditionnelle pour préparer l’automatisation infra.

6. **(Implication) Sécurité CI/CD**  
   - Les jobs `infra`, `build-and-push`, `deploy` consomment encore des clés AWS stockées dans `secrets.*`. Activer l’authentification OIDC (`id-token: write`) et supprimer les clés longues durées améliorerait la posture.  
   - Ajouter Trivy FS/Image, tfsec/checkov, npm audit et Dependabot transformerait cette pipeline en chaîne DevSecOps complète ; coupler `terraform plan` à un `planfile` approuvé avant `apply` renforcerait l’audit trail.     

**Sécurité CI** : Les secrets AWS sont reçus via `secrets.*`, mais il faut compléter par `OIDC` (fédération GitHub → AWS) pour supprimer les clés longues durées, ajouter des scanners (Trivy FS/Image, tfsec/checkov, npm audit) et publier des attestations SLSA si nécessaire.

## 5. La Sécurité (DevSecOps)

- **Surface d’attaque réduite** : images non-root (backend `USER appuser`, frontend `nginx`), `securityContext` `runAsNonRoot`, ingress TLS géré par cert-manager et `nginx.ingress.kubernetes.io/ssl-redirect`.
- **Points à renforcer** :
  1. **IAM/IRSA** : Les roles `aws_iam_role.cluster/node` utilisent les policies AWS gérées (EKSClusterPolicy, EKSVPCResourceController…). En prod, créer des policies dédiées, chiffrer etcd avec KMS et utiliser IRSA pour les pods qui accéderont à AWS (S3, SQS…).  
  2. **NetworkPolicy** : aujourd’hui le trafic Est-Ouest est ouvert. Ajouter des `NetworkPolicy` restreignant les flux `frontend → backend` et `ingress → frontend` alignera la posture sur le moindre privilège réseau.  
  3. **Secrets & configuration** : externaliser les secrets via AWS Secrets Manager/SSM + `SealedSecret`, supprimer les placeholders `sed` pour adopter `kustomize`/`helm` ou un opérateur GitOps (ArgoCD/Flux) ; chiffrer la base SQLite ou migrer vers RDS avec chiffrement au repos.
- **CI renforcée** : l’ajout de Trivy, tfsec, npm audit et d’un `dependabot` programmé transformerait la pipeline actuelle en véritable démarche DevSecOps (CVE, misconfig IaC, dépendances JS/Python).

## 6. Pitch d’introduction

> Pour répondre à votre besoin technique, j’ai construit une chaîne DevOps complète sur AWS/EKS pilotée par Terraform, du build Docker jusqu’au run Kubernetes. Automatisation : l’infra VPC/EKS/ECR est codée en modules Terraform, les images FastAPI/React sont multi‑stage et la pipeline GitHub Actions enchaîne lint, tests, build ECR et déploiement kubectl avec traçabilité par SHA. Maintenabilité : FastAPI + SQLModel documentent l’API, les tests et le script de renouvellement garantissent la cohérence métier, et le découplage React/Nginx permet d’itérer sur l’expérience utilisateur sans toucher à l’API. Lucidité : j’assume SQLite, le state Terraform local et l’absence de secret store pour accélérer le MVP, tout en préparant la montée en charge (Ansible Bastion, backend S3, observabilité, GitOps/FinOps) pour une bascule vers la production critique.