"""
Tests unitaires pour les modèles de données
"""
import pytest
from datetime import date
from sqlmodel import Session
from pydantic import ValidationError

from models import Subscription, SubscriptionCreate, SubscriptionResponse


class TestSubscriptionModel:
    """Tests pour le modèle Subscription (base de données)"""
    
    def test_create_subscription(self, session):
        """Test de création d'un abonnement dans la base de données"""
        subscription = Subscription(
            name="Netflix",
            price=17.99,
            billing_cycle="Monthly",
            next_billing_date=date(2024, 12, 15),
            usage_count=0
        )
        
        session.add(subscription)
        session.commit()
        session.refresh(subscription)
        
        assert subscription.id is not None
        assert subscription.name == "Netflix"
        assert subscription.price == 17.99
        assert subscription.billing_cycle == "Monthly"
        assert subscription.usage_count == 0
    
    def test_subscription_default_usage_count(self, session):
        """Test que usage_count par défaut est 0"""
        subscription = Subscription(
            name="Spotify",
            price=10.99,
            billing_cycle="Monthly",
            next_billing_date=date(2024, 12, 20)
        )
        
        session.add(subscription)
        session.commit()
        session.refresh(subscription)
        
        assert subscription.usage_count == 0
    
    def test_subscription_update_usage_count(self, session, sample_subscription):
        """Test de mise à jour du compteur d'utilisation"""
        assert sample_subscription.usage_count == 0
        
        sample_subscription.usage_count = 5
        session.add(sample_subscription)
        session.commit()
        session.refresh(sample_subscription)
        
        assert sample_subscription.usage_count == 5


class TestSubscriptionCreate:
    """Tests pour le modèle SubscriptionCreate (validation d'entrée)"""
    
    def test_valid_subscription_create(self):
        """Test de création valide"""
        data = SubscriptionCreate(
            name="Netflix",
            price=17.99,
            billing_cycle="Monthly",
            next_billing_date=date(2024, 12, 15)
        )
        
        assert data.name == "Netflix"
        assert data.price == 17.99
        assert data.billing_cycle == "Monthly"
    
    def test_subscription_create_required_fields(self):
        """Test que tous les champs sont requis"""
        with pytest.raises(ValidationError):
            SubscriptionCreate(name="Netflix")  # Manque price, billing_cycle, etc.
    
    def test_subscription_create_price_validation(self):
        """Test de validation du prix (doit être un nombre)"""
        with pytest.raises(ValidationError):
            SubscriptionCreate(
                name="Netflix",
                price="invalid",  # Doit être un nombre
                billing_cycle="Monthly",
                next_billing_date=date(2024, 12, 15)
            )
    
    def test_subscription_create_date_validation(self):
        """Test de validation de la date"""
        with pytest.raises(ValidationError):
            SubscriptionCreate(
                name="Netflix",
                price=17.99,
                billing_cycle="Monthly",
                next_billing_date="invalid-date"  # Doit être une date
            )


class TestSubscriptionResponse:
    """Tests pour le modèle SubscriptionResponse (réponse API)"""
    
    def test_subscription_response_from_model(self, sample_subscription):
        """Test de conversion d'un modèle Subscription en SubscriptionResponse"""
        response = SubscriptionResponse.model_validate(sample_subscription)
        
        assert response.id == sample_subscription.id
        assert response.name == sample_subscription.name
        assert response.price == sample_subscription.price
        assert response.usage_count == sample_subscription.usage_count
    
    def test_subscription_response_required_fields(self):
        """Test que tous les champs sont requis dans la réponse"""
        with pytest.raises(ValidationError):
            SubscriptionResponse(id=1, name="Netflix")  # Manque price, etc.

