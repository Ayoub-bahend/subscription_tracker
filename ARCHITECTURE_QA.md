# Q&A – Présentation Architecture SubTracker

Ce document prépare les réponses clés associées au diagramme d’architecture (version actuelle ci-dessous) et aux questions fréquentes d’un jury technique.

```mermaid
flowchart LR
    classDef nodeContent font-size:14px,stroke-width:1px,stroke:#333,color:#000,rx:5,ry:5,fill:#fff;
    classDef awsService fill:#FF9900,color:white,stroke:#333,stroke-width:1px,rx:5,ry:5;
    classDef k8sRes fill:#326CE5,color:white,stroke:#333,stroke-width:1px,rx:5,ry:5;
    classDef tool fill:#E1E4E8,color:#000,stroke:#333,stroke-width:1px,rx:5,ry:5;
    classDef monitoring fill:#CCCCCC,color:#000,stroke:#333,stroke-width:1px,rx:5,ry:5;
    classDef upcoming fill:#CBA3FF,color:white,stroke:#333,stroke-width:1px,rx:5,ry:5;

    subgraph DevZone["💻 Developer Zone"]
        Dev["User / Dev"]:::tool
        Git["Git Repo (App + IaC)"]:::tool
        Dev -->|Push| Git
    end

    subgraph CICD["⚙️ CI/CD Pipeline"]
        Lint["Lint & Tests"]:::tool
        TF_Plan["Terraform Plan / Apply"]:::tool
        Build["Build and Push Docker Images"]:::tool
        Deploy["Deploy to Kubernetes"]:::tool
        Git -->|Trigger| Lint -->|Success| TF_Plan --> Build --> Deploy
    end

    subgraph AWS["☁️ AWS Cloud"]
        subgraph VPC["VPC"]
            ECR["ECR Registry"]:::awsService
            ALB["Load Balancer"]:::awsService
            RDS["RDS (Future)"]:::upcoming
            subgraph EKS_Cluster["EKS Cluster"]
                Ingress["Ingress Controller"]:::k8sRes
                Svc["Services"]:::k8sRes
                WorkerNodes["Worker Nodes (EC2)"]:::awsService
                subgraph Pods["Workloads"]
                    Backend["Backend Pods"]:::k8sRes
                    Frontend["Frontend Pods"]:::k8sRes
                end
                PVC["PVC SQLite"]:::k8sRes
            end
            Bastion["Bastion / Admin Node"]:::upcoming
            Monitoring["Monitoring / Logging"]:::upcoming
        end
    end

    Ansible["Ansible"]:::tool

    TF_Plan -.->|Provision| VPC & EKS_Cluster & ECR & RDS & WorkerNodes
    Build -->|Push Image| ECR
    Deploy -->|Deploy Manifests| EKS_Cluster
    ECR -.->|Pull Image| Backend & Frontend

    Dev -->|HTTP Access| ALB
    ALB --> Ingress --> Svc --> Backend & Frontend
    Backend --> PVC
    Backend -.->|Future Migration| RDS

    Monitoring -->|Scrape Metrics| Backend & Frontend & WorkerNodes
    Ansible -->|Config & Hardening| Bastion

    class Dev,Git,Lint,TF_Plan,Build,Deploy,Ansible nodeContent
```

---

## 1. Flux Terraform : Plan ou Apply ?
- **Aujourd’hui** : le job `infra` de GitHub Actions exécute `terraform plan` puis `terraform apply -auto-approve`. Les variables `TF_VAR_environment` basculent automatiquement entre `dev` et `prod` selon la branche.
- **Gouvernance** : sur `main`, l’apply est contrôlé par des protections de branche. Pour un contexte entreprise, on ajoute un `planfile` signé + approbation manuelle (GitHub Environments).
- **Ops** : l’apply garde la VPC/EKS/ECR en phase avec Git. En cas d’incident, un simple re-run redéploie l’infra à l’identique.

## 2. Worker Nodes EC2 : rôle et maintenance
- **Rôle** : EKS Control Plane (managé) orchestre, mais les pods tournent réellement sur un node group d’instances EC2 `t3.medium` (défini dans `terraform/modules/eks`). Ils montent les volumes (`PVC SQLite`), gèrent les quotas CPU/Mémoire et téléchargent les images depuis ECR.
- **Maintenance** : EKS Managed Node Group applique automatiquement les AMI sécurisées AWS. Les mises à jour se font via `terraform apply` (rolling upgrade) et peuvent être automatisées via des `aws eks update-nodegroup-version`.

## 3. Pourquoi garder SQLite + PVC si RDS est dessiné ?
- **MVP** : un volume RWO + SQLite suffit pour un usage mono-utilisateur. Cela évite de gérer RDS et simplifie le développement.
- **Roadmap** : le bloc RDS apparaît pour montrer la trajectoire. Le plan de migration consiste à utiliser SQLModel (compatible PostgreSQL), un pipeline de migration Alembic et un service RDS multi-AZ avec sauvegardes automatiques.

## 4. Secrets / ConfigMaps sur le schema
- **Actuel** : les manifestes n’embarquent pas encore de `Secret` Kubernetes, car l’application n’utilise pas d’API tierce. Les endpoints backend sont injectés via `VITE_API_URL` ou proxy Nginx.
- **Plan** : basculer vers AWS Secrets Manager + `external-secrets` ou `SealedSecrets` pour stocker les clés (API, DSN). `ConfigMap` portera la config non sensible (CORS, features flags).

## 5. Monitoring / Logging
- **En place** : Terraform active `enabled_cluster_log_types` (API, audit, scheduler). Les logs control-plane sont centralisés dans CloudWatch.
- **Manquant** : DaemonSet Fluent Bit/CloudWatch pour les logs applicatifs, Prometheus (ou AWS Managed Prometheus) pour les métriques pods/nodes, et Grafana pour la visualisation.
- **Message oral** : “Le bloc Monitoring du schéma symbolise la prochaine itération : Fluent Bit pour les logs, Prometheus/Grafana pour les métriques, AWS X-Ray pour le tracing.”

## 6. Ansible & Bastion
- **État** : les rôles `ansible/roles/{common,docker,security}` sont prêts mais non exécutés en prod. Ils servent de POC pour durcir une machine bastion (UFW, fail2ban, Docker, kubectl, AWS CLI).
- **Usage prévu** : fournir un point d’entrée SSH/SSM pour l’équipe Ops, auditer les accès, lancer des playbooks de remédiation. On peut l’activer dès qu’un Bastion EC2 est provisionné ou basculer vers AWS Systems Manager si l’on veut du “bastionless”.

## 7. Ingress et TLS
- **Schéma** : ALB (ou NLB) en front, puis Ingress Controller NGINX dans EKS.
- **Implémentation** : `k8s/ingress.yaml` utilise `cert-manager.io/cluster-issuer: letsencrypt-prod` et force `ssl-redirect`. En prod, l’ALB reçoit un certificat ACM, puis proxifie vers l’ingress interne.
- **Point à défendre** : expliquer comment sont gérés les certificats (Let’s Encrypt via cert-manager) et que l’ingress NGINX offre une couche de routage interne.

## 8. Sécurité des secrets CI/CD
- **Etat** : les jobs `infra`, `build-and-push`, `deploy` consomment encore `AWS_ACCESS_KEY_ID/SECRET_ACCESS_KEY`.
- **Réponse** : “Nous sommes déjà prêts à passer à OIDC GitHub → AWS. La configuration `permissions: id-token: write` est en place dans le job `infra`. Il reste à remplacer les secrets par un rôle IAM fédéré.”
- **Renfort** : mentionner l’ajout prochain de scanners (Trivy FS/Image, tfsec, npm audit) et de Dependabot.

## 9. Reprise après incident / sauvegardes
- **Infra** : Terraform décrit tout ; le backend S3 du state est prêt à être activé (commenté dans `terraform/main.tf`). L’activation + DynamoDB lock offrira un plan de reprise documenté.
- **Données** : aujourd’hui, le volume SQLite est sauvegardé via snapshots EBS/NFS. Lors de la migration RDS, on bénéficiera des snapshots automatiques et de la réplication multi-AZ.
- **Communication** : “Pour ce MVP, la bascule DR consiste à rejouer Terraform + restaurer le volume `backend-db`. La trajectoire RDS renforce ce point.”

## 10. Mise à jour des nodes EC2
- **Procédure** : EKS Managed Node Group supporte le rolling upgrade ; Terraform permet de changer la version ou l’AMI, ce qui recrée les instances automatiquement.
- **Observabilité** : Kubectl `cordon/drain` et `kubectl get nodes` sont intégrés au runbook. On peut brancher `karpenter` ou `cluster-autoscaler` plus tard pour gérer les nouveaux types d’instances.

## 11. SQLite vs RDS
- **Argument** : MVP = rapidité et zero-cost. Les tests démontrent la validité de la logique métier sans attendre la mise en place d’un service managé.
- **Transition** : SQLModel reste compatible PostgreSQL. On planifie une migration progressive (shadow write, double run, bascule). Le schéma mentionne RDS pour montrer aux évaluateurs qu’on pense déjà à la scalabilité.

## 12. Rotation des secrets / API Keys
- **Actuel** : secrets stockés dans GitHub Secrets et variables d’environnement locales.
- **Plan** : AWS Secrets Manager + `external-secrets` pour synchroniser automatiquement vers Kubernetes, rotation gérée par AWS. Pour le pipeline, passage à GitHub OIDC et suppression des clés statiques.

## 13. Questions possibles sur le dessin
- **“Pourquoi Monitoring pointe vers les worker nodes ?”** – Parce qu’on prévoit de scruter les métriques Kubelet (Node Exporter/CloudWatch) pour la santé infra en plus des pods.
- **“Comment Ansible est relié au cluster ?”** – Il configure un bastion/OS (packages, hardening) qui peut ensuite exécuter `kubectl` ou servir de relais SSH/SSM.
- **“Que se passe-t-il si Terraform échoue ?”** – Le job `infra` échoue, bloque les jobs suivants (`build-and-push` dépend de `infra`). L’équipe corrige et relance, garantissant que l’app n’est déployée que sur une infra cohérente.

---

### Résumé à citer
> “Le schéma illustre un flux Git → GitHub Actions → Terraform qui bâtit AWS (VPC, EKS, ECR), puis Kubernetes orchestre les conteneurs Docker. Ansible reste la brique de durcissement OS/Bastion. Les modules AWS (ECR, ALB, EKS, Worker Nodes) sont réels aujourd’hui ; RDS, monitoring poussé et secret management seront ajoutés à court terme. Chaque question du jury renvoie à une trajectoire déjà prévue, pas à une zone d’ombre.”

ARCHITECTURE_QA.md