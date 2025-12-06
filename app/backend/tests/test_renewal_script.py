"""
Tests pour le script de renouvellement automatique
"""
import pytest
import pendulum
from datetime import date, timedelta
from sqlmodel import Session, create_engine, SQLModel
import tempfile
import os
import sys
from pathlib import Path

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from models import Subscription
from renewal_script import renew_subscriptions


@pytest.fixture
def test_db_for_renewal():
    """Créer une base de données temporaire pour les tests de renouvellement"""
    db_fd, db_path = tempfile.mkstemp(suffix='.db')
    test_engine = create_engine(f"sqlite:///{db_path}", echo=False)
    SQLModel.metadata.create_all(test_engine)
    
    yield test_engine, db_path
    
    os.close(db_fd)
    os.unlink(db_path)


class TestRenewalScript:
    """Tests pour le script de renouvellement"""
    
    def test_renewal_monthly_subscription(self, test_db_for_renewal):
        """Test du renouvellement d'un abonnement mensuel"""
        engine, db_path = test_db_for_renewal
        
        with Session(engine) as session:
            # Créer un abonnement mensuel avec date de facturation hier
            yesterday = (pendulum.now() - timedelta(days=1)).date()
            subscription = Subscription(
                name="Netflix",
                price=17.99,
                billing_cycle="Monthly",
                next_billing_date=yesterday,
                usage_count=10
            )
            session.add(subscription)
            session.commit()
            session.refresh(subscription)
            original_id = subscription.id
        
        # Exécuter le script de renouvellement avec l'engine de test
        # On remplace temporairement l'engine dans renewal_script
        import importlib
        renewal_script = importlib.import_module('renewal_script')
        original_engine = renewal_script.engine
        renewal_script.engine = engine
        
        try:
            renew_subscriptions()
        finally:
            renewal_script.engine = original_engine
        
        # Vérifier les changements
        with Session(engine) as session:
            subscription = session.get(Subscription, original_id)
            assert subscription.usage_count == 0  # Réinitialisé
            # La date devrait être repoussée d'un mois
            next_billing = pendulum.date(yesterday.year, yesterday.month, yesterday.day)
            expected_date_pendulum = next_billing.add(months=1)
            expected_date = date(expected_date_pendulum.year, expected_date_pendulum.month, expected_date_pendulum.day)
            assert subscription.next_billing_date == expected_date
    
    def test_renewal_yearly_subscription(self, test_db_for_renewal):
        """Test du renouvellement d'un abonnement annuel"""
        engine, db_path = test_db_for_renewal
        
        with Session(engine) as session:
            # Créer un abonnement annuel avec date de facturation hier
            yesterday = (pendulum.now() - timedelta(days=1)).date()
            subscription = Subscription(
                name="Adobe Annual",
                price=299.99,
                billing_cycle="Yearly",
                next_billing_date=yesterday,
                usage_count=50
            )
            session.add(subscription)
            session.commit()
            session.refresh(subscription)
            original_id = subscription.id
        
        # Exécuter le script de renouvellement
        import renewal_script
        original_engine = renewal_script.engine
        renewal_script.engine = engine
        renew_subscriptions()
        renewal_script.engine = original_engine
        
        # Vérifier les changements
        with Session(engine) as session:
            subscription = session.get(Subscription, original_id)
            assert subscription.usage_count == 0
            # La date devrait être repoussée d'un an
            next_billing = pendulum.date(yesterday.year, yesterday.month, yesterday.day)
            expected_date_pendulum = next_billing.add(years=1)
            expected_date = date(expected_date_pendulum.year, expected_date_pendulum.month, expected_date_pendulum.day)
            assert subscription.next_billing_date == expected_date
    
    def test_renewal_no_subscriptions_due(self, test_db_for_renewal):
        """Test qu'aucun renouvellement n'est fait si la date n'est pas passée"""
        engine, db_path = test_db_for_renewal
        
        with Session(engine) as session:
            # Créer un abonnement avec date de facturation dans le futur
            future_date = (pendulum.now() + timedelta(days=10)).date()
            subscription = Subscription(
                name="Netflix",
                price=17.99,
                billing_cycle="Monthly",
                next_billing_date=future_date,
                usage_count=5
            )
            session.add(subscription)
            session.commit()
            session.refresh(subscription)
            original_id = subscription.id
        
        # Exécuter le script de renouvellement
        import renewal_script
        original_engine = renewal_script.engine
        renewal_script.engine = engine
        renew_subscriptions()
        renewal_script.engine = original_engine
        
        # Vérifier qu'aucun changement n'a été fait
        with Session(engine) as session:
            subscription = session.get(Subscription, original_id)
            assert subscription.usage_count == 5  # Pas changé
            assert subscription.next_billing_date == future_date  # Pas changé
    
    def test_renewal_multiple_subscriptions(self, test_db_for_renewal):
        """Test du renouvellement de plusieurs abonnements"""
        engine, db_path = test_db_for_renewal
        
        with Session(engine) as session:
            yesterday = (pendulum.now() - timedelta(days=1)).date()
            tomorrow = (pendulum.now() + timedelta(days=1)).date()
            
            # Abonnement 1 : à renouveler
            sub1 = Subscription(
                name="Netflix",
                price=17.99,
                billing_cycle="Monthly",
                next_billing_date=yesterday,
                usage_count=10
            )
            
            # Abonnement 2 : à renouveler
            sub2 = Subscription(
                name="Spotify",
                price=10.99,
                billing_cycle="Monthly",
                next_billing_date=yesterday,
                usage_count=20
            )
            
            # Abonnement 3 : pas encore à renouveler
            sub3 = Subscription(
                name="Adobe",
                price=29.99,
                billing_cycle="Monthly",
                next_billing_date=tomorrow,
                usage_count=5
            )
            
            session.add_all([sub1, sub2, sub3])
            session.commit()
            session.refresh(sub1)
            session.refresh(sub2)
            session.refresh(sub3)
            
            ids = [sub1.id, sub2.id, sub3.id]
        
        # Exécuter le script de renouvellement
        import renewal_script
        original_engine = renewal_script.engine
        renewal_script.engine = engine
        renew_subscriptions()
        renewal_script.engine = original_engine
        
        # Vérifier les changements
        with Session(engine) as session:
            s1 = session.get(Subscription, ids[0])
            s2 = session.get(Subscription, ids[1])
            s3 = session.get(Subscription, ids[2])
            
            # Les deux premiers doivent être renouvelés
            assert s1.usage_count == 0
            assert s2.usage_count == 0
            
            # Le troisième ne doit pas être renouvelé
            assert s3.usage_count == 5

