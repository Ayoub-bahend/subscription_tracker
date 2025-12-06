from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlmodel import Session, select, create_engine, SQLModel
from typing import List
import os

from models import Subscription, SubscriptionCreate, SubscriptionResponse, DashboardData

app = FastAPI(title="SubTracker API")

# CORS middleware pour permettre les requêtes depuis le frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base de données SQLite
# En production Docker, utiliser /app/data, sinon le répertoire local
if os.path.exists("/app/data"):
    db_path = "/app/data/subscriptions.db"
else:
    db_path = os.path.join(os.path.dirname(__file__), "subscriptions.db")
engine = create_engine(f"sqlite:///{db_path}", echo=True)

# Créer les tables au démarrage
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

@app.on_event("startup")
def on_startup():
    create_db_and_tables()


@app.post("/subscriptions", response_model=SubscriptionResponse)
def create_subscription(subscription: SubscriptionCreate):
    """Créer un nouvel abonnement"""
    with Session(engine) as session:
        db_subscription = Subscription(
            name=subscription.name,
            price=subscription.price,
            billing_cycle=subscription.billing_cycle,
            next_billing_date=subscription.next_billing_date,
            usage_count=0
        )
        session.add(db_subscription)
        session.commit()
        session.refresh(db_subscription)
        return SubscriptionResponse.model_validate(db_subscription)


@app.get("/subscriptions", response_model=List[SubscriptionResponse])
def get_subscriptions():
    """Récupérer tous les abonnements"""
    with Session(engine) as session:
        subscriptions = session.exec(select(Subscription)).all()
        return [SubscriptionResponse.model_validate(sub) for sub in subscriptions]


@app.post("/subscriptions/{subscription_id}/increment")
def increment_usage(subscription_id: int):
    """Incrémenter le compteur d'utilisation et retourner le coût par utilisation"""
    with Session(engine) as session:
        subscription = session.get(Subscription, subscription_id)
        if not subscription:
            raise HTTPException(status_code=404, detail="Abonnement non trouvé")
        
        subscription.usage_count += 1
        session.add(subscription)
        session.commit()
        session.refresh(subscription)
        
        # Calculer le coût par utilisation
        cost_per_use = subscription.price / subscription.usage_count if subscription.usage_count > 0 else subscription.price
        
        return {
            "usage_count": subscription.usage_count,
            "cost_per_use": round(cost_per_use, 2),
            "subscription": SubscriptionResponse.model_validate(subscription)
        }


@app.delete("/subscriptions/{subscription_id}")
def delete_subscription(subscription_id: int):
    """Supprimer un abonnement"""
    with Session(engine) as session:
        subscription = session.get(Subscription, subscription_id)
        if not subscription:
            raise HTTPException(status_code=404, detail="Abonnement non trouvé")
        
        session.delete(subscription)
        session.commit()
        return {"message": "Abonnement supprimé avec succès"}


@app.get("/dashboard", response_model=DashboardData)
def get_dashboard():
    """Récupérer les données du dashboard avec calculs"""
    with Session(engine) as session:
        subscriptions = session.exec(select(Subscription)).all()
        
        if not subscriptions:
            return DashboardData(
                subscriptions=[],
                total_cost=0,
                total_usage=0,
                most_valuable=[],
                least_valuable=[]
            )
        
        # Calculer les métriques
        total_cost = sum(sub.price for sub in subscriptions)
        total_usage = sum(sub.usage_count for sub in subscriptions)
        
        # Calculer le coût par utilisation pour chaque abonnement
        subscriptions_with_cpu = []
        for sub in subscriptions:
            cost_per_use = sub.price / sub.usage_count if sub.usage_count > 0 else sub.price
            subscriptions_with_cpu.append({
                "subscription": SubscriptionResponse.model_validate(sub),
                "cost_per_use": round(cost_per_use, 2)
            })
        
        # Trier par coût par utilisation (le plus rentable = usage_count élevé, prix faible)
        # Pour "most_valuable", on cherche ceux avec le plus faible cost_per_use (hors 0 usage)
        valuable = [s for s in subscriptions_with_cpu if s["subscription"].usage_count > 0]
        valuable_sorted = sorted(valuable, key=lambda x: x["cost_per_use"])
        most_valuable = [s["subscription"] for s in valuable_sorted[:3]]
        
        # Pour "least_valuable", on cherche ceux avec 0 usage ou coût par utilisation élevé
        least_valuable_list = [s for s in subscriptions_with_cpu if s["subscription"].usage_count == 0]
        least_valuable_list.extend([s for s in subscriptions_with_cpu if s["subscription"].usage_count > 0])
        least_valuable_sorted = sorted(least_valuable_list, key=lambda x: (
            x["subscription"].usage_count == 0,  # D'abord ceux à 0 usage
            -x["cost_per_use"]  # Puis par coût par utilisation décroissant
        ))
        least_valuable = [s["subscription"] for s in least_valuable_sorted[:3]]
        
        return DashboardData(
            subscriptions=[s["subscription"] for s in subscriptions_with_cpu],
            total_cost=round(total_cost, 2),
            total_usage=total_usage,
            most_valuable=most_valuable,
            least_valuable=least_valuable
        )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

