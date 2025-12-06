"""
Configuration et fixtures pour les tests pytest
"""

import os
import tempfile
from datetime import date

import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session, SQLModel, create_engine

# CORRECTION ICI : On retire 'ENGINE' car il n'est pas utilisé directement
from main import app
from models import Subscription


@pytest.fixture(scope="function")
def test_db_engine():
    """Créer une base de données SQLite temporaire pour chaque test"""
    # Créer un fichier temporaire pour la base de données
    db_fd, db_path = tempfile.mkstemp(suffix=".db")

    # Créer l'engine avec la base de test
    engine = create_engine(f"sqlite:///{db_path}", echo=False)

    # Créer les tables
    SQLModel.metadata.create_all(engine)

    yield engine

    # Nettoyage après le test
    engine.dispose()
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture(scope="function")
def session(test_db_engine):
    """Créer une session de base de données pour chaque test"""
    with Session(test_db_engine) as db_session:
        yield db_session


@pytest.fixture(scope="function")
def client(test_db_engine):
    """Créer un client de test FastAPI avec une base de données de test"""
    # Note: SQLModel.metadata.create_all is already called in test_db_engine

    # Remplacer temporairement l'engine dans main.py
    import main

    # Sauvegarder l'engine original (qui est maintenant ENGINE en majuscules)
    original_engine = main.ENGINE

    # Remplacer par l'engine de test
    main.ENGINE = test_db_engine

    # Créer le client de test
    with TestClient(app) as test_client:
        yield test_client

    # Restaurer l'engine original
    main.ENGINE = original_engine


@pytest.fixture
def sample_subscription_data():
    """Données d'exemple pour un abonnement"""
    return {
        "name": "Netflix",
        "price": 17.99,
        "billing_cycle": "Monthly",
        "next_billing_date": date(2024, 12, 15),
    }


@pytest.fixture
def sample_subscription(session, sample_subscription_data):
    """Créer un abonnement de test dans la base de données"""
    # pylint: disable=redefined-outer-name
    subscription = Subscription(**sample_subscription_data, usage_count=0)
    session.add(subscription)
    session.commit()
    session.refresh(subscription)
    return subscription


@pytest.fixture
def multiple_subscriptions(session):
    """Créer plusieurs abonnements de test"""
    subscriptions_data = [
        {
            "name": "Netflix",
            "price": 17.99,
            "billing_cycle": "Monthly",
            "next_billing_date": date(2024, 12, 15),
            "usage_count": 5,
        },
        {
            "name": "Spotify",
            "price": 10.99,
            "billing_cycle": "Monthly",
            "next_billing_date": date(2024, 12, 20),
            "usage_count": 30,
        },
        {
            "name": "Adobe",
            "price": 29.99,
            "billing_cycle": "Monthly",
            "next_billing_date": date(2024, 12, 25),
            "usage_count": 0,
        },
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
    