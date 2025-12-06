# 🧪 Guide des Tests - SubTracker

Ce guide explique comment exécuter et comprendre les tests du projet SubTracker.

## 📋 Prérequis

Assurez-vous d'avoir installé les dépendances de test :

```bash
pip install -r ../requirements.txt
```

## 🚀 Exécution des Tests

### Tous les tests

```bash
cd backend
pytest
```

### Avec couverture de code

```bash
pytest --cov=. --cov-report=html --cov-report=term
```

### Tests spécifiques

```bash
# Tests unitaires uniquement
pytest tests/test_models.py tests/test_calculations.py

# Tests d'intégration uniquement
pytest tests/test_integration.py

# Un fichier spécifique
pytest tests/test_models.py

# Une fonction de test spécifique
pytest tests/test_models.py::TestSubscriptionModel::test_create_subscription
```

### Avec détails

```bash
pytest -v
```

### Mode verbose avec output

```bash
pytest -v -s
```

## 📁 Structure des Tests

```
backend/
├── tests/
│   ├── __init__.py
│   ├── test_models.py          # Tests unitaires pour les modèles
│   ├── test_calculations.py    # Tests unitaires pour les calculs
│   ├── test_integration.py     # Tests d'intégration pour l'API
│   └── test_renewal_script.py  # Tests pour le script de renouvellement
├── conftest.py                 # Fixtures pytest partagées
└── pytest.ini                  # Configuration pytest
```

## 🧩 Types de Tests

### 1. Tests Unitaires (`test_models.py`, `test_calculations.py`)

Testent des composants isolés :
- Validation des modèles
- Calculs métier (coût par utilisation)
- Logique pure sans dépendances externes

**Exemples :**
- Création d'un abonnement
- Calcul du coût par utilisation
- Validation des données d'entrée

### 2. Tests d'Intégration (`test_integration.py`)

Testent le comportement complet de l'API :
- Endpoints HTTP
- Interactions avec la base de données
- Flux complets utilisateur

**Exemples :**
- Créer un abonnement via API
- Incrémenter le compteur d'utilisation
- Récupérer le dashboard
- Flux complet : création → utilisation → suppression

### 3. Tests du Script de Renouvellement (`test_renewal_script.py`)

Testent la logique de renouvellement automatique :
- Réinitialisation des compteurs
- Mise à jour des dates de facturation
- Gestion des abonnements mensuels/annuels

## 🔧 Fixtures

Les fixtures dans `conftest.py` fournissent :

- `test_db` : Base de données SQLite temporaire
- `session` : Session SQLModel pour les tests
- `client` : Client de test FastAPI
- `sample_subscription_data` : Données d'exemple
- `sample_subscription` : Abonnement de test créé en DB
- `multiple_subscriptions` : Plusieurs abonnements de test

## 📊 Couverture de Code

Générer un rapport de couverture :

```bash
pytest --cov=. --cov-report=html
```

Ouvrir le rapport HTML :

```bash
# Sur Linux/Mac
open htmlcov/index.html

# Sur Windows
start htmlcov/index.html
```

## ✅ Meilleures Pratiques

1. **Tests isolés** : Chaque test est indépendant
2. **Base de données temporaire** : Chaque test utilise sa propre DB
3. **Fixtures réutilisables** : Code commun dans `conftest.py`
4. **Noms descriptifs** : Les noms de tests expliquent ce qu'ils testent
5. **AAA Pattern** : Arrange, Act, Assert

## 🐛 Dépannage

### Erreur "Module not found"

```bash
# S'assurer d'être dans le bon répertoire
cd backend
# Installer les dépendances
pip install -r ../requirements.txt
```

### Erreur de base de données

Les tests utilisent des bases de données temporaires qui sont automatiquement nettoyées. Si vous rencontrez des erreurs, vérifiez que les fichiers `.db` temporaires sont bien supprimés.

### Tests qui échouent

Vérifiez :
1. La structure de la base de données correspond au code
2. Les imports sont corrects
3. Les fixtures sont bien définies

## 📈 Objectifs de Couverture

- **Modèles** : 100% de couverture
- **Endpoints API** : 90%+ de couverture
- **Calculs métier** : 100% de couverture
- **Script de renouvellement** : 90%+ de couverture

## 🔄 Intégration Continue

Ces tests peuvent être intégrés dans un pipeline CI/CD :

```yaml
# Exemple GitHub Actions
- name: Run tests
  run: |
    cd backend
    pytest --cov=. --cov-report=xml
```

## 📝 Ajouter de Nouveaux Tests

1. Créer une fonction dans le fichier de test approprié
2. Nommer la fonction `test_*`
3. Utiliser les fixtures disponibles
4. Suivre le pattern AAA (Arrange, Act, Assert)
5. Ajouter des assertions claires

**Exemple :**

```python
def test_new_feature(client):
    # Arrange
    data = {"key": "value"}
    
    # Act
    response = client.post("/endpoint", json=data)
    
    # Assert
    assert response.status_code == 200
    assert response.json()["result"] == "expected"
```

