"""
Configuration et fixtures pour les tests pytest
"""
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))


import pytest
from sqlmodel import Session, SQLModel, create_engine
from fastapi.testclient import TestClient
from datetime import date
import tempfile
import os

from main import app, create_db_and_tables
from models import Subscription


@pytest.fixture(scope="function")
def test_db():
    """Créer une base de données SQLite temporaire pour chaque test"""
    # Créer un fichier temporaire pour la base de données
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    
    # Créer l'engine avec la base de test
    test_engine = create_engine(f"sqlite:///{db_path}", echo=False)
    
    # Créer les tables
    SQLModel.metadata.create_all(test_engine)
    
    yield test_engine
    
    # Nettoyage après le test
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture(scope="function")
def session(test_db):
    """Créer une session de base de données pour chaque test"""
    with Session(test_db) as session:
        yield session


@pytest.fixture(scope="function")
def client(test_db):
    """Créer un client de test FastAPI avec une base de données de test"""
    # Créer les tables dans la base de test
    SQLModel.metadata.create_all(test_db)
    
    # Remplacer temporairement l'engine dans main.py
    import main
    original_engine = main.engine
    
    # Remplacer par l'engine de test
    main.engine = test_db
    
    # Créer le client de test
    test_client = TestClient(app)
    
    yield test_client
    
    # Restaurer l'engine original
    main.engine = original_engine


@pytest.fixture
def sample_subscription_data():
    """Données d'exemple pour un abonnement"""
    return {
        "name": "Netflix",
        "price": 17.99,
        "billing_cycle": "Monthly",
        "next_billing_date": date(2024, 12, 15)
    }


@pytest.fixture
def sample_subscription(session, sample_subscription_data):
    """Créer un abonnement de test dans la base de données"""
    subscription = Subscription(**sample_subscription_data, usage_count=0)
    session.add(subscription)
    session.commit()
    session.refresh(subscription)
    return subscription


@pytest.fixture
def multiple_subscriptions(session):
    """Créer plusieurs abonnements de test"""
    subscriptions_data = [
        {"name": "Netflix", "price": 17.99, "billing_cycle": "Monthly", 
         "next_billing_date": date(2024, 12, 15), "usage_count": 5},
        {"name": "Spotify", "price": 10.99, "billing_cycle": "Monthly", 
         "next_billing_date": date(2024, 12, 20), "usage_count": 30},
        {"name": "Adobe", "price": 29.99, "billing_cycle": "Monthly", 
         "next_billing_date": date(2024, 12, 25), "usage_count": 0},
    ]
    
    subscriptions = []
    for data in subscriptions_data:
        sub = Subscription(**data)
        session.add(sub)
        subscriptions.append(sub)
    
    session.commit()
    for sub in subscriptions:
        session.refresh(sub)
    
    return subscriptions

