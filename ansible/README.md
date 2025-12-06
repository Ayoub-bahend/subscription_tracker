# Ansible - Configuration des Serveurs

Ce répertoire contient les playbooks Ansible pour configurer les serveurs créés par Terraform.

## Structure

```
ansible/
├── playbook.yml           # Playbook principal
├── inventory.yml          # Inventaire des serveurs
└── roles/
    ├── common/            # Rôle pour configuration de base
    ├── docker/            # Rôle pour installation Docker
    └── security/          # Rôle pour sécurisation des serveurs
```

## Prérequis

- Ansible >= 2.9
- Accès SSH aux serveurs (clé SSH configurée)
- Privilèges sudo sur les serveurs

## Utilisation

### 1. Configurer l'inventaire

Modifier `inventory.yml` avec les IPs/DNS des serveurs créés par Terraform :

```yaml
all:
  children:
    servers:
      hosts:
        server1:
          ansible_host: 10.0.1.100
          ansible_user: ubuntu
```

### 2. Tester la connexion

```bash
ansible all -i inventory.yml -m ping
```

### 3. Exécuter le playbook

```bash
ansible-playbook -i inventory.yml playbook.yml
```

### 4. Exécuter un rôle spécifique

```bash
ansible-playbook -i inventory.yml playbook.yml --tags docker
```

## Rôles

### common

Configuration de base :
- Mise à jour du système
- Installation des packages de base
- Configuration du fuseau horaire
- Désactivation du swap

### docker

Installation et configuration de Docker :
- Installation Docker CE
- Installation kubectl
- Installation AWS CLI
- Configuration des permissions

### security

Sécurisation des serveurs :
- Installation fail2ban
- Configuration du pare-feu UFW
- Désactivation root login SSH
- Configuration des mises à jour automatiques

## Tags

Utiliser les tags pour exécuter des parties spécifiques :

- `common` : Rôle common uniquement
- `docker` : Rôle docker uniquement
- `security` : Rôle security uniquement

```bash
ansible-playbook -i inventory.yml playbook.yml --tags docker,security
```

## Bonnes Pratiques

- ✅ Utilisation de rôles pour organiser le code
- ✅ Variables pour éviter le hardcoding
- ✅ Handlers pour redémarrer les services
- ✅ Idempotence (peut être exécuté plusieurs fois)
- ✅ Sécurité : pas de root login, fail2ban, UFW

