from sqlmodel import SQLModel, Field
from typing import Optional, List
from datetime import date
from pydantic import BaseModel


class Subscription(SQLModel, table=True):
    """Modèle de base de données pour un abonnement"""
    id: Optional[int] = Field(default=None, primary_key=True)
    name: str
    price: float
    billing_cycle: str  # "Monthly" ou "Yearly"
    next_billing_date: date
    usage_count: int = 0


class SubscriptionCreate(BaseModel):
    """Modèle pour créer un abonnement"""
    name: str
    price: float
    billing_cycle: str
    next_billing_date: date


class SubscriptionResponse(BaseModel):
    """Modèle de réponse pour un abonnement"""
    id: int
    name: str
    price: float
    billing_cycle: str
    next_billing_date: date
    usage_count: int
    
    class Config:
        from_attributes = True


class DashboardData(BaseModel):
    """Modèle de réponse pour le dashboard"""
    subscriptions: List[SubscriptionResponse]
    total_cost: float
    total_usage: int
    most_valuable: List[SubscriptionResponse]
    least_valuable: List[SubscriptionResponse]

