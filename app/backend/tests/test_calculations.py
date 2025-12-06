"""
Tests unitaires pour les calculs métier (coût par utilisation, etc.)
"""

from datetime import date
import pytest

# Ensure PYTHONPATH is set so this import works
from models import Subscription


class TestCostPerUseCalculations:
    """Tests pour le calcul du coût par utilisation"""

    @pytest.mark.parametrize(
        "name, price, usage, expected, margin",
        [
            ("Netflix", 17.99, 0, 17.99, 0.01),
            ("Netflix", 17.99, 1, 17.99, 0.01),
            ("Spotify", 10.99, 30, 0.366, 0.01),
            ("Adobe", 29.99, 2, 14.995, 0.01),
        ],
    )
    def test_calculate_cost_per_use(self, name, price, usage, expected, margin):
        """
        Test paramétré du coût par utilisation.
        Remplace les tests individuels pour éviter la duplication de code (R0801).
        """
        subscription = Subscription(
            name=name,
            price=price,
            billing_cycle="Monthly",
            next_billing_date=date(2024, 12, 15),
            usage_count=usage,
        )

        if subscription.usage_count > 0:
            cost_per_use = subscription.price / subscription.usage_count
        else:
            cost_per_use = subscription.price

        assert cost_per_use == pytest.approx(expected, rel=margin)


class TestDashboardCalculations:
    """Tests pour les calculs du dashboard"""

    def test_total_cost_calculation(self, multiple_subscriptions):
        """Test du calcul du coût total"""
        total_cost = sum(sub.price for sub in multiple_subscriptions)

        # 17.99 + 10.99 + 29.99 = 58.97
        assert total_cost == pytest.approx(58.97, rel=1e-2)

    def test_total_usage_calculation(self, multiple_subscriptions):
        """Test du calcul de l'utilisation totale"""
        total_usage = sum(sub.usage_count for sub in multiple_subscriptions)

        # 5 + 30 + 0 = 35
        assert total_usage == 35

    def test_most_valuable_sorting(self, multiple_subscriptions):
        """Test du tri pour trouver les services les plus rentables"""
        # Calculer cost_per_use pour chaque abonnement
        subscriptions_with_cpu = []
        for sub in multiple_subscriptions:
            if sub.usage_count > 0:
                cost_per_use = sub.price / sub.usage_count
                subscriptions_with_cpu.append(
                    {"subscription": sub, "cost_per_use": cost_per_use}
                )

        # Trier par cost_per_use croissant (le plus rentable en premier)
        sorted_valuable = sorted(
            subscriptions_with_cpu, key=lambda x: x["cost_per_use"]
        )

        # Spotify devrait être en premier (0.366), puis Netflix (3.598)
        assert sorted_valuable[0]["subscription"].name == "Spotify"
        assert sorted_valuable[1]["subscription"].name == "Netflix"

    def test_least_valuable_sorting(self, multiple_subscriptions):
        """Test du tri pour trouver les services les moins rentables"""
        subscriptions_with_cpu = []
        for sub in multiple_subscriptions:
            cost_per_use = (
                sub.price / sub.usage_count if sub.usage_count > 0 else sub.price
            )
            subscriptions_with_cpu.append(
                {"subscription": sub, "cost_per_use": cost_per_use}
            )

        # Trier : d'abord ceux à 0 usage, puis par cost_per_use décroissant
        # On utilise not() pour que False (usage_count==0) vienne en premier
        sorted_least_valuable = sorted(
            subscriptions_with_cpu,
            key=lambda x: (not x["subscription"].usage_count == 0, -x["cost_per_use"]),
        )

        # Adobe devrait être en premier (0 usage), puis Netflix (le plus cher par use)
        assert sorted_least_valuable[0]["subscription"].name == "Adobe"
        assert sorted_least_valuable[0]["subscription"].usage_count == 0
