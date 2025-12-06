"""
Tests pour le script de renouvellement automatique
"""

# pylint: disable=redefined-outer-name
import os
import tempfile
from datetime import date, timedelta

import pendulum
import pytest
from sqlmodel import Session, SQLModel, create_engine

# Ensure PYTHONPATH includes backend/ so these work
from models import Subscription
import renewal_script


@pytest.fixture
def test_db_engine():
    """Créer une base de données temporaire pour les tests de renouvellement"""
    db_fd, db_path = tempfile.mkstemp(suffix=".db")
    engine = create_engine(f"sqlite:///{db_path}", echo=False)
    SQLModel.metadata.create_all(engine)

    yield engine

    # Cleanup
    engine.dispose()
    os.close(db_fd)
    os.unlink(db_path)


@pytest.fixture
def mock_renewal_engine(test_db_engine):
    """
    Fixture qui remplace temporairement l'engine du script
    de renouvellement par notre base de test.
    """
    original_engine = renewal_script.engine
    renewal_script.engine = test_db_engine
    yield
    renewal_script.engine = original_engine


class TestRenewalScript:
    """Tests pour le script de renouvellement"""

    def test_renewal_monthly_subscription(self, test_db_engine, mock_renewal_engine):
        """Test du renouvellement d'un abonnement mensuel"""
        # pylint: disable=unused-argument
        with Session(test_db_engine) as session:
            # Créer un abonnement mensuel avec date de facturation hier
            yesterday = (pendulum.now() - timedelta(days=1)).date()
            subscription = Subscription(
                name="Netflix",
                price=17.99,
                billing_cycle="Monthly",
                next_billing_date=yesterday,
                usage_count=10,
            )
            session.add(subscription)
            session.commit()
            session.refresh(subscription)
            original_id = subscription.id

        # Exécuter le script
        renewal_script.renew_subscriptions()

        # Vérifier les changements
        with Session(test_db_engine) as session:
            subscription = session.get(Subscription, original_id)
            assert subscription.usage_count == 0

            # Calcul de la date attendue
            prev_date = pendulum.date(yesterday.year, yesterday.month, yesterday.day)
            new_date = prev_date.add(months=1)
            expected = date(new_date.year, new_date.month, new_date.day)

            assert subscription.next_billing_date == expected

    def test_renewal_yearly_subscription(self, test_db_engine, mock_renewal_engine):
        """Test du renouvellement d'un abonnement annuel"""
        # pylint: disable=unused-argument
        with Session(test_db_engine) as session:
            yesterday = (pendulum.now() - timedelta(days=1)).date()
            subscription = Subscription(
                name="Adobe Annual",
                price=299.99,
                billing_cycle="Yearly",
                next_billing_date=yesterday,
                usage_count=50,
            )
            session.add(subscription)
            session.commit()
            session.refresh(subscription)
            original_id = subscription.id

        renewal_script.renew_subscriptions()

        with Session(test_db_engine) as session:
            subscription = session.get(Subscription, original_id)
            assert subscription.usage_count == 0

            # Calcul de la date attendue (+1 an)
            prev_date = pendulum.date(yesterday.year, yesterday.month, yesterday.day)
            new_date = prev_date.add(years=1)
            expected = date(new_date.year, new_date.month, new_date.day)

            assert subscription.next_billing_date == expected

    def test_renewal_no_subscriptions_due(self, test_db_engine, mock_renewal_engine):
        """Test qu'aucun renouvellement n'est fait si la date n'est pas passée"""
        # pylint: disable=unused-argument
        with Session(test_db_engine) as session:
            future_date = (pendulum.now() + timedelta(days=10)).date()
            subscription = Subscription(
                name="Netflix",
                price=17.99,
                billing_cycle="Monthly",
                next_billing_date=future_date,
                usage_count=5,
            )
            session.add(subscription)
            session.commit()
            session.refresh(subscription)
            original_id = subscription.id

        renewal_script.renew_subscriptions()

        with Session(test_db_engine) as session:
            subscription = session.get(Subscription, original_id)
            assert subscription.usage_count == 5
            assert subscription.next_billing_date == future_date

    def test_renewal_multiple_subscriptions(self, test_db_engine, mock_renewal_engine):
        """Test du renouvellement de plusieurs abonnements"""
        # pylint: disable=unused-argument, too-many-locals
        with Session(test_db_engine) as session:
            yesterday = (pendulum.now() - timedelta(days=1)).date()
            tomorrow = (pendulum.now() + timedelta(days=1)).date()

            sub_netflix = Subscription(
                name="Netflix",
                price=17.99,
                billing_cycle="Monthly",
                next_billing_date=yesterday,
                usage_count=10,
            )
            sub_spotify = Subscription(
                name="Spotify",
                price=10.99,
                billing_cycle="Monthly",
                next_billing_date=yesterday,
                usage_count=20,
            )
            sub_adobe = Subscription(
                name="Adobe",
                price=29.99,
                billing_cycle="Monthly",
                next_billing_date=tomorrow,
                usage_count=5,
            )

            session.add_all([sub_netflix, sub_spotify, sub_adobe])
            session.commit()
            # Capture IDs
            ids = {
                "netflix": sub_netflix.id,
                "spotify": sub_spotify.id,
                "adobe": sub_adobe.id,
            }

        renewal_script.renew_subscriptions()

        with Session(test_db_engine) as session:
            netflix = session.get(Subscription, ids["netflix"])
            spotify = session.get(Subscription, ids["spotify"])
            adobe = session.get(Subscription, ids["adobe"])

            # Les deux premiers doivent être renouvelés
            assert netflix.usage_count == 0
            assert spotify.usage_count == 0

            # Le troisième ne doit pas être renouvelé
            assert adobe.usage_count == 5
