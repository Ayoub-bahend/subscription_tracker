# 📐 Décisions Architecturales - SubTracker

Ce document justifie tous les choix techniques du projet SubTracker, en présentant les alternatives considérées et en expliquant pourquoi les technologies sélectionnées sont optimales pour ce projet.

---

## 🏗️ 1. Architecture Générale : Backend/Frontend Séparés

### Choix : Architecture Microservices avec API REST

**Technologies :**
- Backend : FastAPI (Python)
- Frontend : React (JavaScript)
- Communication : API REST over HTTP/JSON

### Alternatives considérées :

#### A. Application Monolithique (Django + Templates)
**Description :** Backend Python avec templates HTML servis directement.

**Avantages :**
- ✅ Déploiement simple (un seul serveur)
- ✅ Pas de problèmes CORS
- ✅ Développement rapide pour petits projets
- ✅ SEO plus simple (HTML côté serveur)

**Inconvénients :**
- ❌ Pas de séparation des responsabilités
- ❌ Difficile à scaler horizontalement
- ❌ Frontend et backend couplés
- ❌ Expérience utilisateur moins réactive
- ❌ Pas de réutilisation possible du backend pour mobile/API

**Pourquoi nous ne l'avons pas choisi :**
SubTracker nécessite une interface utilisateur très réactive (Quick Tracker avec feedback immédiat), des mises à jour en temps réel, et une architecture qui permettrait facilement d'ajouter une application mobile plus tard. Le découplage backend/frontend offre beaucoup plus de flexibilité.

#### B. Application Full-Stack (Next.js/Remix)
**Description :** Framework React avec API intégrée (Server Components, API Routes).

**Avantages :**
- ✅ Un seul langage (JavaScript/TypeScript)
- ✅ SEO excellent avec SSR
- ✅ Bon pour le marketing et pages publiques
- ✅ Déploiement simplifié

**Inconvénients :**
- ❌ Python backend plus adapté pour l'analyse de données
- ❌ Moins flexible pour API standalone
- ❌ Courbe d'apprentissage plus raide
- ❌ Performance backend moins optimale

**Pourquoi nous ne l'avons pas choisi :**
Pour un projet de tracking analytique avec calculs de métriques complexes, Python offre une meilleure expérience de développement et des bibliothèques plus matures pour la manipulation de données.

#### C. Architecture Serverless (AWS Lambda + API Gateway)
**Description :** Backend serverless avec fonctions Lambda, frontend sur S3/CloudFront.

**Avantages :**
- ✅ Scalabilité automatique
- ✅ Pas de gestion de serveurs
- ✅ Coût bas pour faible trafic
- ✅ Haute disponibilité

**Inconvénients :**
- ❌ Cold start latence
- ❌ Complexité de déploiement
- ❌ Vendor lock-in
- ❌ Débogage plus difficile
- ❌ Coût élevé à grande échelle
- ❌ SQLite non adapté (besoin d'une DB managée)

**Pourquoi nous ne l'avons pas choisi :**
SubTracker est conçu pour un usage personnel/local. La complexité et les coûts d'une architecture serverless ne sont pas justifiés. Un déploiement Docker simple répond mieux aux besoins.

### ✅ Notre choix : Backend/Frontend Séparés (API REST)

**Justification :**
1. **Flexibilité** : Le backend peut servir plusieurs clients (web, mobile, CLI)
2. **Indépendance** : Backend et frontend peuvent évoluer séparément
3. **Scalabilité** : Possibilité de scaler chaque partie indépendamment
4. **Réutilisabilité** : L'API REST peut être utilisée par d'autres applications
5. **Meilleure séparation des responsabilités** : Chaque équipe peut travailler indépendamment
6. **Performance** : Optimisations spécifiques possibles pour chaque partie

**Architecture choisie :**
```
┌─────────────┐         HTTP/JSON        ┌─────────────┐
│   React     │ ←──────────────────────→ │   FastAPI   │
│  Frontend   │      API REST            │   Backend   │
│  (Port 80)  │                          │  (Port 8000)│
└─────────────┘                          └─────────────┘
                                                    │
                                                    ▼
                                            ┌─────────────┐
                                            │   SQLite    │
                                            │  Database   │
                                            └─────────────┘
```

---

## 🐍 2. Backend : Pourquoi FastAPI ?

### Choix : FastAPI (Python 3.11)

### Alternatives considérées :

#### A. Django + Django REST Framework
**Description :** Framework web Python complet avec module REST.

**Avantages :**
- ✅ Très mature et stable
- ✅ ORM puissant (Django ORM)
- ✅ Admin panel automatique
- ✅ Écosystème énorme
- ✅ Sécurité intégrée (CSRF, XSS protection)
- ✅ Excellent pour projets complexes

**Inconvénients :**
- ❌ Plus verbeux (plus de code boilerplate)
- ❌ Performance moins bonne que FastAPI
- ❌ Documentation API auto moins élégante
- ❌ Courbe d'apprentissage plus raide
- ❌ Overhead pour une simple API REST

**Pourquoi nous ne l'avons pas choisi :**
FastAPI est plus adapté pour une API REST pure. Django apporte beaucoup de fonctionnalités (admin, templates, etc.) que nous n'utilisons pas, créant un overhead inutile.

#### B. Flask + Flask-RESTful
**Description :** Framework minimaliste Python avec extension REST.

**Avantages :**
- ✅ Très simple et léger
- ✅ Très flexible
- ✅ Grand écosystème d'extensions
- ✅ Courbe d'apprentissage douce

**Inconvénients :**
- ❌ Pas de validation automatique avec Pydantic
- ❌ Pas de documentation API automatique (Swagger)
- ❌ Performance moins bonne que FastAPI
- ❌ Type hints moins bien intégrés
- ❌ Plus de code manuel nécessaire

**Pourquoi nous ne l'avons pas choisi :**
FastAPI combine la simplicité de Flask avec la validation automatique et la génération de documentation, offrant un meilleur DX (Developer Experience).

#### C. Express.js / NestJS (Node.js)
**Description :** Framework JavaScript backend.

**Avantages :**
- ✅ Un seul langage (JavaScript/TypeScript)
- ✅ Très performant avec Node.js
- ✅ Grand écosystème npm
- ✅ Async/await natif

**Inconvénients :**
- ❌ Python meilleur pour l'analyse de données
- ❌ Écosystème de data science moins riche
- ❌ Gestion des dates moins intuitive
- ❌ Pourrait nécessiter TypeScript pour la robustesse

**Pourquoi nous ne l'avons pas choisi :**
Python est supérieur pour les calculs analytiques, manipulation de dates, et offre de meilleures bibliothèques pour ce type de projet.

#### D. Go (Gin/Echo)
**Description :** Langage compilé performant.

**Avantages :**
- ✅ Performance exceptionnelle
- ✅ Compilation en binaire unique
- ✅ Concurrent par design
- ✅ Faible consommation mémoire

**Inconvénients :**
- ❌ Syntaxe moins expressive
- ❌ Écosystème data science limité
- ❌ Développement moins rapide
- ❌ Overkill pour notre use case
- ❌ Moins adapté pour scripts analytiques

**Pourquoi nous ne l'avons pas choisi :**
La performance brute n'est pas un enjeu pour SubTracker. Python offre un meilleur compromis entre productivité et performance pour ce projet.

### ✅ Notre choix : FastAPI

**Justification :**

1. **Performance exceptionnelle** : Asynchrone, comparable à Node.js et Go
2. **Validation automatique** : Intégration native avec Pydantic pour validation de types
3. **Documentation auto** : Swagger/OpenAPI généré automatiquement à `/docs`
4. **Type hints** : Support natif Python type hints pour meilleure maintenabilité
5. **Simple et intuitif** : Syntaxe claire, facile à apprendre
6. **Écosystème Python** : Accès à toutes les bibliothèques Python (data science, dates, etc.)
7. **Async/await** : Support natif pour requêtes asynchrones
8. **Standards modernes** : Basé sur OpenAPI 3.0, JSON Schema

**Exemple de simplicité FastAPI :**
```python
@app.post("/subscriptions", response_model=SubscriptionResponse)
def create_subscription(subscription: SubscriptionCreate):
    # Validation automatique, documentation auto, type safety
    ...
```

---

## 💾 3. Base de Données : SQLite vs Alternatives

### Choix : SQLite

### Alternatives considérées :

#### A. PostgreSQL
**Description :** Base de données relationnelle robuste et scalable.

**Avantages :**
- ✅ Très performant pour gros volumes
- ✅ ACID complet
- ✅ Concurrence multi-utilisateurs excellente
- ✅ Fonctionnalités avancées (JSON, full-text search)
- ✅ Standard de l'industrie
- ✅ Extensions puissantes

**Inconvénients :**
- ❌ Nécessite un serveur séparé
- ❌ Configuration et maintenance plus complexe
- ❌ Overhead pour un usage personnel
- ❌ Déploiement plus complexe
- ❌ Ressources système plus importantes

**Pourquoi nous ne l'avons pas choisi :**
SQLite est parfait pour un usage personnel/single-user. PostgreSQL apporterait de la complexité inutile sans bénéfice réel pour notre cas d'usage.

#### B. MySQL/MariaDB
**Description :** Base de données relationnelle populaire.

**Avantages :**
- ✅ Très répandu
- ✅ Bonne performance
- ✅ Bien documenté

**Inconvénients :**
- ❌ Nécessite un serveur
- ❌ Configuration requise
- ❌ Même overhead que PostgreSQL pour notre cas

**Pourquoi nous ne l'avons pas choisi :**
Même raisonnement que PostgreSQL : trop de complexité pour un usage personnel.

#### C. MongoDB (NoSQL)
**Description :** Base de données documentaire NoSQL.

**Avantages :**
- ✅ Flexible (schema-less)
- ✅ Bon pour données non structurées
- ✅ Scalabilité horizontale
- ✅ JSON natif

**Inconvénients :**
- ❌ Pas de relations ACID fortes
- ❌ Pas adapté pour données relationnelles
- ❌ Nécessite un serveur
- ❌ Plus complexe pour requêtes simples
- ❌ Overkill pour notre modèle de données simple

**Pourquoi nous ne l'avons pas choisi :**
Notre modèle de données est clairement relationnel (Subscriptions avec relations futures possibles). SQL offre une meilleure garantie d'intégrité.

#### D. Redis (Key-Value)
**Description :** Store clé-valeur en mémoire.

**Avantages :**
- ✅ Ultra rapide
- ✅ Simple
- ✅ Parfait pour cache

**Inconvénients :**
- ❌ Pas de persistance durable par défaut
- ❌ Pas de requêtes complexes
- ❌ Pas de relations
- ❌ Données perdues si crash

**Pourquoi nous ne l'avons pas choisi :**
Trop limité pour notre cas. Nous avons besoin de requêtes et de persistance.

### ✅ Notre choix : SQLite

**Justification :**

1. **Zéro configuration** : Aucun serveur à installer ou maintenir
2. **Fichier unique** : Facile à sauvegarder, copier, restaurer
3. **ACID complet** : Garanties transactionnelles comme PostgreSQL
4. **Suffisant pour usage personnel** : Supporte des milliers de requêtes/jour facilement
5. **Intégration native Python** : Support SQLite dans la stdlib Python
6. **Portable** : Base de données = un fichier `.db` transférable partout
7. **Parfait pour Docker** : Peut être monté comme volume simplement
8. **SQL standard** : Migration future vers PostgreSQL possible facilement

**Quand migrer vers PostgreSQL ?**
- Si usage multi-utilisateurs concurrent
- Si volume de données très important (>100GB)
- Si besoin de réplication
- Si besoin de fonctionnalités avancées (full-text search, etc.)

**Pour SubTracker :** SQLite est parfait. Un utilisateur, quelques abonnements, quelques milliers d'utilisations/mois → SQLite gère cela sans problème.

---

## 🗄️ 4. ORM : SQLModel vs Alternatives

### Choix : SQLModel

### Alternatives considérées :

#### A. SQLAlchemy Core
**Description :** ORM Python low-level.

**Avantages :**
- ✅ Contrôle total
- ✅ Performance maximale
- ✅ Très flexible
- ✅ Écriture SQL possible

**Inconvénients :**
- ❌ Beaucoup de code boilerplate
- ❌ Pas de type hints intégrés
- ❌ Validation séparée nécessaire
- ❌ Plus verbeux

**Pourquoi nous ne l'avons pas choisi :**
Trop de code répétitif. SQLModel offre la même puissance avec moins de code.

#### B. Django ORM
**Description :** ORM de Django.

**Avantages :**
- ✅ Très mature
- ✅ Migration automatique
- ✅ Admin panel
- ✅ Bien documenté

**Inconvénients :**
- ❌ Couplé à Django
- ❌ Pas compatible avec FastAPI
- ❌ Syntaxe moins moderne
- ❌ Type hints limités

**Pourquoi nous ne l'avons pas choisi :**
Non compatible avec FastAPI. SQLModel est fait pour FastAPI.

#### C. Peewee
**Description :** ORM Python simple et léger.

**Avantages :**
- ✅ Simple et intuitif
- ✅ Léger
- ✅ Bonne documentation

**Inconvénients :**
- ❌ Moins puissant que SQLAlchemy
- ❌ Validation séparée nécessaire
- ❌ Type hints moins bien intégrés
- ❌ Écosystème plus petit

**Pourquoi nous ne l'avons pas choisi :**
SQLModel offre la même simplicité avec la puissance de SQLAlchemy et validation intégrée.

#### D. Tortoise ORM
**Description :** ORM asynchrone Python.

**Avantages :**
- ✅ Async natif
- ✅ Inspiré de Django ORM
- ✅ Migrations automatiques

**Inconvénients :**
- ❌ Moins mature
- ❌ Écosystème plus petit
- ❌ Documentation moins complète
- ❌ Type hints moins intégrés

**Pourquoi nous ne l'avons pas choisi :**
SQLModel, créé par le créateur de FastAPI, est mieux intégré et offre async via SQLAlchemy 2.0.

### ✅ Notre choix : SQLModel

**Justification :**

1. **Créé par le créateur de FastAPI** : Intégration parfaite avec FastAPI
2. **Type hints natifs** : Modèles = types Python, validation automatique
3. **Pydantic + SQLAlchemy** : Combine validation Pydantic et puissance SQLAlchemy
4. **Un seul modèle** : Même classe pour DB et API (DRY principle)
5. **Validation automatique** : Pas besoin de schémas séparés
6. **Code minimal** : Moins de boilerplate que SQLAlchemy seul
7. **Compatible SQLAlchemy** : Toute la puissance SQLAlchemy disponible
8. **Modern Python** : Type hints, dataclasses, etc.

**Exemple de simplicité SQLModel :**
```python
class Subscription(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    price: float
    # Un seul modèle pour DB et validation API !
```

**Avantage clé :** Le même modèle sert pour :
- La base de données (table SQL)
- La validation API (Pydantic)
- Les réponses API (sérialisation JSON)

---

## 📅 5. Gestion des Dates : Pendulum vs Alternatives

### Choix : Pendulum

### Alternatives considérées :

#### A. datetime standard Python
**Description :** Module datetime de la stdlib.

**Avantages :**
- ✅ Inclus dans Python (pas de dépendance)
- ✅ Standard
- ✅ Bien connu

**Inconvénients :**
- ❌ API verbeuse
- ❌ Gestion timezone complexe
- ❌ Pas de formatage intuitif
- ❌ Calculs de durées laborieux

**Pourquoi nous ne l'avons pas choisi :**
Pendulum offre une API beaucoup plus intuitive pour manipuler les dates, particulièrement important pour le renouvellement mensuel.

#### B. Arrow
**Description :** Bibliothèque Python pour dates plus simples.

**Avantages :**
- ✅ API simple
- ✅ Formatage intuitif
- ✅ Légère

**Inconvénients :**
- ❌ Moins puissante que Pendulum
- ❌ Performance moins bonne
- ❌ Moins maintenue activement
- ❌ Gestion timezone moins robuste

**Pourquoi nous ne l'avons pas choisi :**
Pendulum est plus moderne, plus performant, et mieux maintenu.

#### C. dateutil
**Description :** Extension du module datetime standard.

**Avantages :**
- ✅ Complète datetime
- ✅ Parsing flexible

**Inconvénients :**
- ❌ API toujours verbeuse
- ❌ Pas d'amélioration majeure sur datetime
- ❌ Timezone toujours complexe

**Pourquoi nous ne l'avons pas choisi :**
Pendulum offre une meilleure API globale.

### ✅ Notre choix : Pendulum

**Justification :**

1. **API intuitive** : `date.add(months=1)` au lieu de calculs complexes
2. **Timezones robustes** : Gestion timezone beaucoup plus simple
3. **Performance** : Plus rapide que datetime standard (C extensions)
4. **Formatage facile** : `.format()` avec tokens intuitifs
5. **Calculs naturels** : Différences de dates très simples
6. **Parsing intelligent** : Comprend beaucoup de formats automatiquement
7. **Immutable par défaut** : Moins de bugs

**Exemple de puissance :**
```python
# Avec Pendulum (simple et clair)
next_billing = today.add(months=1)

# Avec datetime standard (verbose et sujet à erreurs)
from dateutil.relativedelta import relativedelta
next_billing = today + relativedelta(months=1)
```

**Pour le script de renouvellement :** Pendulum simplifie énormément la logique de calcul des dates de facturation mensuelles/annuelles.

---

## ⚛️ 6. Frontend : React vs Alternatives

### Choix : React 18

### Alternatives considérées :

#### A. Vue.js 3
**Description :** Framework JavaScript progressif.

**Avantages :**
- ✅ Courbe d'apprentissage douce
- ✅ Syntaxe template intuitive
- ✅ Documentation excellente
- ✅ Performance très bonne
- ✅ Écosystème solide

**Inconvénients :**
- ❌ Écosystème légèrement plus petit que React
- ❌ Jobs market moins large
- ❌ Certaines entreprises préfèrent React

**Pourquoi nous ne l'avons pas choisi :**
React a été choisi pour sa plus large adoption et écosystème, mais Vue.js serait également un excellent choix. C'est une question de préférence d'équipe.

#### B. Svelte / SvelteKit
**Description :** Framework compilé, pas de runtime.

**Avantages :**
- ✅ Bundle très léger
- ✅ Pas de virtual DOM
- ✅ Syntaxe simple
- ✅ Performance exceptionnelle

**Inconvénients :**
- ❌ Écosystème plus petit
- ❌ Moins d'outils disponibles
- ❌ Adoption plus limitée
- ❌ Certaines bibliothèques manquantes

**Pourquoi nous ne l'avons pas choisi :**
Écosystème moins mature pour Chart.js et autres librairies nécessaires. React offre plus de flexibilité.

#### C. Angular
**Description :** Framework TypeScript complet.

**Avantages :**
- ✅ TypeScript natif
- ✅ Architecture très structurée
- ✅ Écosystème complet
- ✅ Bon pour grandes équipes

**Inconvénients :**
- ❌ Courbe d'apprentissage raide
- ❌ Beaucoup de concepts à apprendre
- ❌ Bundle plus lourd
- ❌ Overkill pour notre projet

**Pourquoi nous ne l'avons pas choisi :**
Trop de complexité pour notre besoin. React offre un meilleur ratio simplicité/puissance.

#### D. Vanilla JavaScript
**Description :** JavaScript pur, pas de framework.

**Avantages :**
- ✅ Aucune dépendance
- ✅ Performance maximale
- ✅ Contrôle total

**Inconvénients :**
- ❌ Énormément de code manuel
- ❌ Pas de réactivité automatique
- ❌ Gestion d'état complexe
- ❌ Pas de composants réutilisables
- ❌ Maintenance difficile

**Pourquoi nous ne l'avons pas choisi :**
Trop de code boilerplate. React offre productivité et maintenabilité.

### ✅ Notre choix : React 18

**Justification :**

1. **Écosystème énorme** : Toutes les bibliothèques nécessaires disponibles
2. **Adoption massive** : Large communauté, nombreux tutoriels
3. **Composants réutilisables** : Architecture modulaire naturelle
4. **Réactivité** : UI se met à jour automatiquement
5. **Hooks modernes** : useState, useEffect simplifient le code
6. **Performance** : Virtual DOM optimisé, React 18 avec concurrent rendering
7. **Flexibilité** : Peut être utilisé progressivement
8. **Jobs market** : Compétences transférables
9. **Tooling mature** : DevTools, hot-reload, etc.

**Pour SubTracker :** React permet de créer rapidement les 3 fenêtres avec des composants réutilisables et une gestion d'état claire.

---

## ⚡ 7. Build Tool : Vite vs Alternatives

### Choix : Vite

### Alternatives considérées :

#### A. Create React App (CRA)
**Description :** Outil officiel pour créer des apps React.

**Avantages :**
- ✅ Officiel React
- ✅ Configuration zéro
- ✅ Bien documenté

**Inconvénients :**
- ❌ Build très lent
- ❌ Hot reload lent
- ❌ Bundle plus lourd
- ❌ Configuration difficile à personnaliser
- ❌ En maintenance (officiellement déprécié)

**Pourquoi nous ne l'avons pas choisi :**
Vite est 10-100x plus rapide pour le dev et le build. CRA est maintenant déprécié en faveur de Vite/Next.js.

#### B. Webpack
**Description :** Bundler JavaScript puissant.

**Avantages :**
- ✅ Très puissant
- ✅ Énorme écosystème de plugins
- ✅ Configuration flexible

**Inconvénients :**
- ❌ Configuration complexe
- ❌ Build lent
- ❌ Hot reload lent
- ❌ Courbe d'apprentissage raide

**Pourquoi nous ne l'avons pas choisi :**
Vite offre la même flexibilité avec une configuration beaucoup plus simple et des performances bien meilleures.

#### C. Parcel
**Description :** Bundler zéro configuration.

**Avantages :**
- ✅ Configuration zéro
- ✅ Rapide

**Inconvénients :**
- ❌ Moins de contrôle
- ❌ Écosystème plus petit
- ❌ Moins mature que Vite
- ❌ Performance moins bonne que Vite

**Pourquoi nous ne l'avons pas choisi :**
Vite offre meilleure performance et plus de flexibilité.

#### D. Next.js
**Description :** Framework React avec SSR.

**Avantages :**
- ✅ SSR/SSG excellent
- ✅ Routing automatique
- ✅ Optimisations automatiques
- ✅ Image optimization

**Inconvénients :**
- ❌ Plus de concepts à apprendre
- ❌ Overkill pour SPA simple
- ❌ Configuration plus complexe
- ❌ Build plus lourd

**Pourquoi nous ne l'avons pas choisi :**
Pour une SPA simple, Vite est plus simple et plus rapide. Next.js apporte de la complexité inutile.

### ✅ Notre choix : Vite

**Justification :**

1. **Performance exceptionnelle** : 
   - Dev server démarre en <1s (vs 10-30s pour CRA/Webpack)
   - Hot Module Replacement instantané
   - Build 10-100x plus rapide

2. **Configuration minimale** : Presque zéro config, mais reste flexible

3. **ESM natif** : Utilise ES modules natifs du navigateur en dev

4. **Optimisé pour production** : Utilise Rollup pour builds optimisés

5. **Out-of-the-box** : Support TypeScript, CSS, etc. sans config

6. **Écosystème moderne** : Compatible avec toutes les libs React modernes

7. **Maintenu activement** : Créé par Evan You (créateur de Vue.js), très actif

**Performance comparée :**
- **CRA dev start** : 30-60 secondes
- **Vite dev start** : <1 seconde ⚡
- **CRA hot reload** : 1-3 secondes
- **Vite hot reload** : <50ms ⚡

**Pour SubTracker :** Vite permet un développement ultra-rapide, crucial pour itérer rapidement sur les 3 fenêtres.

---

## 📊 8. Graphiques : Chart.js vs Alternatives

### Choix : Chart.js + react-chartjs-2

### Alternatives considérées :

#### A. Recharts
**Description :** Bibliothèque React native pour graphiques.

**Avantages :**
- ✅ Composants React purs
- ✅ Déclaratif
- ✅ Bonne documentation
- ✅ Customizable

**Inconvénients :**
- ❌ Performance moins bonne pour gros datasets
- ❌ Animations moins fluides
- ❌ Moins de types de graphiques
- ❌ Bundle plus lourd

**Pourquoi nous ne l'avons pas choisi :**
Chart.js offre meilleure performance et animations plus fluides, importante pour le Dashboard analytique.

#### B. D3.js
**Description :** Bibliothèque de visualisation de données low-level.

**Avantages :**
- ✅ Contrôle total
- ✅ Très puissant
- ✅ Customisation infinie

**Inconvénients :**
- ❌ Très verbeux (beaucoup de code)
- ❌ Courbe d'apprentissage raide
- ❌ Pas de composants React natifs
- ❌ Overkill pour graphiques simples

**Pourquoi nous ne l'avons pas choisi :**
Trop de code pour des graphiques simples. Chart.js offre la même qualité visuelle avec 10x moins de code.

#### C. Victory
**Description :** Bibliothèque React pour graphiques.

**Avantages :**
- ✅ Composants React
- ✅ Animations fluides
- ✅ Bien maintenu

**Inconvénients :**
- ❌ Bundle plus lourd
- ❌ Écosystème plus petit
- ❌ Moins populaire que Chart.js

**Pourquoi nous ne l'avons pas choisi :**
Chart.js a un écosystème plus large et est plus performant.

#### D. Plotly.js
**Description :** Bibliothèque interactive pour visualisation.

**Avantages :**
- ✅ Très interactive
- ✅ Zoom, pan natifs
- ✅ Beaucoup de types de graphiques

**Inconvénients :**
- ❌ Bundle très lourd
- ❌ Overkill pour notre besoin
- ❌ Configuration complexe

**Pourquoi nous ne l'avons pas choisi :**
Trop lourd pour notre besoin simple. Chart.js est plus léger et suffisant.

### ✅ Notre choix : Chart.js + react-chartjs-2

**Justification :**

1. **Performance** : Optimisé pour animations fluides, important pour le Dashboard

2. **Facilité d'utilisation** : API simple, graphiques créés rapidement

3. **Animations** : Transitions fluides pour meilleure UX

4. **Types de graphiques** : Tous les types nécessaires (bar, line, pie, etc.)

5. **Personnalisation** : Couleurs, axes, tooltips facilement customizables

6. **Écosystème** : Très populaire, nombreux exemples et tutoriels

7. **Taille** : Bundle raisonnable (~200KB)

8. **Maintenance** : Très actif, mises à jour régulières

**Pour le Dashboard :** Chart.js permet de créer rapidement le "Baromètre de Rentabilité" avec animations et couleurs conditionnelles.

---

## 🌐 9. HTTP Client : Axios vs Alternatives

### Choix : Axios

### Alternatives considérées :

#### A. fetch (natif)
**Description :** API native du navigateur.

**Avantages :**
- ✅ Pas de dépendance
- ✅ Standard moderne
- ✅ Supporté partout

**Inconvénients :**
- ❌ Pas de timeout automatique
- ❌ Pas d'intercepteurs
- ❌ Gestion d'erreur manuelle
- ❌ Pas de transformation auto JSON
- ❌ Pas de requêtes simultanées facilitées

**Pourquoi nous ne l'avons pas choisi :**
Axios offre une meilleure DX avec intercepteurs, timeout, et gestion d'erreur automatique.

#### B. ky
**Description :** Client HTTP moderne et minimal.

**Avantages :**
- ✅ API moderne (async/await)
- ✅ Léger
- ✅ Timeout intégré
- ✅ Bonne gestion d'erreur

**Inconvénients :**
- ❌ Écosystème plus petit
- ❌ Moins de fonctionnalités que Axios
- ❌ Moins de plugins

**Pourquoi nous ne l'avons pas choisi :**
Axios est plus mature et offre plus de fonctionnalités (intercepteurs, etc.).

#### C. SWR / React Query
**Description :** Bibliothèques pour data fetching avec cache.

**Avantages :**
- ✅ Cache automatique
- ✅ Revalidation
- ✅ Gestion d'état serveur

**Inconvénients :**
- ❌ Plus de concepts à apprendre
- ❌ Overkill pour notre cas simple
- ❌ Nécessite un setup

**Pourquoi nous ne l'avons pas choisi :**
Pour SubTracker, les données changent fréquemment et ne nécessitent pas de cache complexe. Axios + useState suffit.

### ✅ Notre choix : Axios

**Justification :**

1. **Intercepteurs** : Facile d'ajouter auth, logging, etc. globalement

2. **Timeout** : Protection contre requêtes bloquées

3. **Transformations auto** : JSON parsing automatique

4. **Gestion d'erreur** : Erreurs HTTP automatiquement rejetées

5. **Requêtes simultanées** : `Promise.all` facilité

6. **Browser + Node** : Même API partout

7. **Mature** : Très stable, bien testé

8. **Documentation** : Excellente documentation et exemples

**Pour SubTracker :** Axios simplifie les appels API avec une configuration centralisée dans `api.js`.

---

## 🐳 10. Containerisation : Docker vs Alternatives

### Choix : Docker + Docker Compose

### Alternatives considérées :

#### A. Kubernetes
**Description :** Orchestration de conteneurs pour production à grande échelle.

**Avantages :**
- ✅ Scalabilité automatique
- ✅ Auto-healing
- ✅ Service mesh
- ✅ Standard industrie

**Inconvénients :**
- ❌ Complexité énorme
- ❌ Overkill pour usage personnel
- ❌ Nécessite cluster
- ❌ Courbe d'apprentissage raide
- ❌ Maintenance importante

**Pourquoi nous ne l'avons pas choisi :**
Trop de complexité pour un projet personnel. Docker Compose suffit amplement.

#### B. Podman
**Description :** Alternative à Docker, daemonless.

**Avantages :**
- ✅ Pas de daemon
- ✅ Rootless par défaut
- ✅ Compatible Docker

**Inconvénients :**
- ❌ Moins mature
- ❌ Écosystème plus petit
- ❌ Compatibilité Docker Compose limitée
- ❌ Moins de ressources disponibles

**Pourquoi nous ne l'avons pas choisi :**
Docker est le standard, plus de documentation et de support communautaire.

#### C. LXC/LXD
**Description :** Containers système (pas applicatifs).

**Avantages :**
- ✅ Containers système complets
- ✅ Performance native

**Inconvénients :**
- ❌ Pas adapté pour applications
- ❌ Plus complexe
- ❌ Moins d'outils

**Pourquoi nous ne l'avons pas choisi :**
LXC est pour containers système, Docker est pour applications. Pas adapté.

#### D. Vagrant
**Description :** Machines virtuelles versionnées.

**Avantages :**
- ✅ VMs complètes
- ✅ Isolation totale

**Inconvénients :**
- ❌ Plus lourd (VM entière)
- ❌ Démarrage plus lent
- ❌ Plus de ressources
- ❌ Overkill pour notre cas

**Pourquoi nous ne l'avons pas choisi :**
Docker est plus léger et plus rapide pour applications.

### ✅ Notre choix : Docker + Docker Compose

**Justification :**

1. **Standard industrie** : Docker est partout, facile à trouver de l'aide

2. **Docker Compose** : Orchestration simple multi-conteneurs parfait pour notre stack

3. **Reproductibilité** : Même environnement dev/prod

4. **Isolation** : Chaque service isolé, pas de conflits

5. **Volumes** : Persistance de données facile (SQLite DB)

6. **Réseau** : Communication inter-services automatique

7. **Hot-reload dev** : Volumes montés pour dev avec rechargement automatique

8. **Build optimisé** : Multi-stage builds pour images légères

9. **Production ready** : Même images pour dev et prod (Nginx en prod)

**Architecture Docker choisie :**
```
┌─────────────────────────────────────┐
│      Docker Compose Network         │
│                                     │
│  ┌──────────────┐   ┌──────────┐   │
│  │   Frontend   │──→│ Backend  │   │
│  │  (Nginx)     │   │(FastAPI) │   │
│  │  Port 80     │   │Port 8000 │   │
│  └──────────────┘   └────┬─────┘   │
│                          │         │
│                    ┌─────▼─────┐   │
│                    │   Volume  │   │
│                    │ (SQLite)  │   │
│                    └───────────┘   │
└─────────────────────────────────────┘
```

**Avantages spécifiques :**
- **Multi-stage builds** : Images légères (frontend = Nginx Alpine)
- **Volumes nommés** : Données persistées même si conteneurs supprimés
- **Networks** : Services communiquent via nom (backend, frontend)
- **Health checks** : Possible d'ajouter des health checks

---

## 🖥️ 11. Serveur Web Frontend : Nginx vs Alternatives

### Choix : Nginx

### Alternatives considérées :

#### A. Apache
**Description :** Serveur web traditionnel.

**Avantages :**
- ✅ Très mature
- ✅ .htaccess flexible
- ✅ Beaucoup de modules

**Inconvénients :**
- ❌ Plus lourd
- ❌ Configuration plus complexe
- ❌ Performance moins bonne
- ❌ Consommation mémoire plus élevée

**Pourquoi nous ne l'avons pas choisi :**
Nginx est plus léger, plus rapide, et plus adapté pour servir des fichiers statiques.

#### B. Caddy
**Description :** Serveur web moderne avec HTTPS automatique.

**Avantages :**
- ✅ HTTPS automatique
- ✅ Configuration simple
- ✅ Bonne performance

**Inconvénients :**
- ❌ Moins de documentation
- ❌ Écosystème plus petit
- ❌ Moins standard

**Pourquoi nous ne l'avons pas choisi :**
Nginx est plus standard, mieux documenté, et parfait pour notre besoin.

#### C. Serveur Node.js (Express/Serve)
**Description :** Servir les fichiers statiques depuis Node.

**Avantages :**
- ✅ Un seul runtime (Node)
- ✅ Configuration JavaScript

**Inconvénients :**
- ❌ Plus de ressources
- ❌ Pas optimisé pour fichiers statiques
- ❌ Moins performant
- ❌ Pas de proxy reverse intégré

**Pourquoi nous ne l'avons pas choisi :**
Nginx est spécialement optimisé pour servir des fichiers statiques et faire du proxy.

### ✅ Notre choix : Nginx

**Justification :**

1. **Performance** : Optimisé pour servir fichiers statiques, très rapide

2. **Proxy reverse** : Proxy vers backend intégré et performant

3. **Léger** : Image Alpine ~5MB, consommation mémoire minimale

4. **Configuration simple** : `nginx.conf` clair et lisible

5. **Compression** : Gzip intégré pour réduire taille des assets

6. **Cache** : Headers Cache-Control pour assets statiques

7. **SPA routing** : `try_files` pour routing React Router

8. **Standard** : Très utilisé, beaucoup de documentation

**Configuration clé :**
```nginx
# Proxy API vers backend
location ~ ^/(subscriptions|dashboard|docs) {
    proxy_pass http://backend:8000;
}

# SPA routing
location / {
    try_files $uri $uri/ /index.html;
}
```

**Pour SubTracker :** Nginx sert parfaitement notre SPA React avec proxy API intégré.

---

## 📦 12. Gestion des Dépendances

### Backend : requirements.txt vs Alternatives

#### Choix : requirements.txt (pip)

**Alternatives :** Poetry, Pipenv, Conda

**Pourquoi requirements.txt :**
- ✅ Standard et universel
- ✅ Simple à comprendre
- ✅ Compatible partout (Docker, CI/CD, etc.)
- ✅ Pas de lock file complexe (pour projet simple)

### Frontend : npm vs Alternatives

#### Choix : npm

**Alternatives :** yarn, pnpm

**Pourquoi npm :**
- ✅ Inclus avec Node.js (pas d'install supplémentaire)
- ✅ Suffisant pour notre projet
- ✅ Standard universel
- ✅ Workspaces si besoin plus tard

---

## 🔄 13. Script de Renouvellement : Cron vs Alternatives

### Choix : Script Python + Cron

**Alternatives :** Celery, APScheduler, Node-cron

**Pourquoi script Python + Cron :**
1. **Simplicité** : Script simple, pas de broker nécessaire
2. **Docker compatible** : Peut s'exécuter dans conteneur
3. **Cron standard** : Fonctionne partout (Linux, Docker, etc.)
4. **Pas de dépendances** : Aucune infrastructure additionnelle

**Pour usage Docker :** Script peut être exécuté via cron dans conteneur ou via cron host.

---

## 📱 14. Architecture Frontend : 3 Fenêtres vs SPA Unique

### Choix : SPA avec Routes (React Router)

**Architecture :**
- Une seule application React
- Navigation via React Router
- 3 "fenêtres" = 3 routes/pages

**Avantages :**
- ✅ Transition fluide entre pages
- ✅ Partage d'état possible
- ✅ Pas de rechargement page
- ✅ Navigation rapide
- ✅ Code réutilisable

**Alternatives :**
- 3 applications séparées → Overhead, duplication de code
- Iframes → Isolation mais pas de partage d'état

**Justification :** SPA offre meilleure UX avec navigation instantanée entre Gestionnaire, Quick Tracker, et Dashboard.

---

## 🔐 15. Sécurité et CORS

### Choix : CORS Middleware FastAPI

**Configuration :**
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
)
```

**Pourquoi :**
- ✅ Contrôle fin des origines autorisées
- ✅ Sécurité par défaut
- ✅ Production : Nginx proxy évite CORS (même origine)

**En production :** Nginx sert frontend et proxy API, donc même origine, pas de CORS nécessaire.

---

## 📈 16. Évolutivité Future

### Choix Actuel → Migrations Possibles

**Si besoin de scaler :**

1. **Base de données** : SQLite → PostgreSQL (même SQL, migration simple)
2. **Backend** : FastAPI → FastAPI + workers (Gunicorn/Uvicorn workers)
3. **Frontend** : React SPA → Next.js (si besoin SEO)
4. **Cache** : Ajouter Redis si nécessaire
5. **Queue** : Ajouter Celery + Redis si tâches async nécessaires

**Architecture actuelle permet évolution progressive sans réécriture complète.**

---

## ✅ Conclusion : Pourquoi Cette Stack est Optimale

### Résumé des Choix

| Composant | Choix | Raison Principale |
|-----------|-------|-------------------|
| **Architecture** | Backend/Frontend séparés | Flexibilité, réutilisabilité |
| **Backend** | FastAPI | Performance + DX exceptionnelle |
| **Database** | SQLite | Simplicité, suffisant pour usage personnel |
| **ORM** | SQLModel | Validation + DB en un seul modèle |
| **Dates** | Pendulum | API intuitive pour calculs |
| **Frontend** | React | Écosystème, composants |
| **Build** | Vite | Performance dev exceptionnelle |
| **Graphiques** | Chart.js | Performance animations, simplicité |
| **HTTP** | Axios | DX, intercepteurs, timeout |
| **Containerisation** | Docker Compose | Standard, simple, efficace |
| **Web Server** | Nginx | Performance, proxy intégré |

### Avantages Globaux de la Stack

1. **Productivité** : Stack moderne, outils rapides, moins de boilerplate
2. **Performance** : FastAPI, Vite, Nginx tous optimisés
3. **Maintenabilité** : Type hints, validation automatique, code clair
4. **Évolutivité** : Architecture permet croissance progressive
5. **Simplicité** : Pas d'over-engineering, juste ce qu'il faut
6. **Standard** : Technologies bien établies, communauté large
7. **Docker-ready** : Containerisation facile, déploiement simple

### Métriques de Qualité

- **Temps de démarrage dev** : <5 secondes (Vite + FastAPI)
- **Taille bundle frontend** : ~500KB (optimisé)
- **Temps de build** : <30 secondes
- **Taille images Docker** : ~150MB (backend) + ~25MB (frontend Nginx)
- **Complexité** : Faible (stack simple mais puissante)

**Cette stack offre le meilleur compromis entre simplicité, performance, et productivité pour SubTracker.**

---

*Document créé pour justifier les décisions architecturales du projet SubTracker.*
*Dernière mise à jour : 2024*

