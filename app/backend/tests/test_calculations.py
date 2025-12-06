"""
Tests unitaires pour les calculs métier (coût par utilisation, etc.)
"""
import pytest
from datetime import date

from models import Subscription


class TestCostPerUseCalculations:
    """Tests pour le calcul du coût par utilisation"""
    
    def test_cost_per_use_zero_usage(self):
        """Test du coût par utilisation quand usage_count = 0"""
        subscription = Subscription(
            name="Netflix",
            price=17.99,
            billing_cycle="Monthly",
            next_billing_date=date(2024, 12, 15),
            usage_count=0
        )
        
        # Quand usage_count = 0, cost_per_use = price
        cost_per_use = subscription.price / subscription.usage_count if subscription.usage_count > 0 else subscription.price
        
        assert cost_per_use == 17.99
    
    def test_cost_per_use_single_usage(self):
        """Test du coût par utilisation avec une seule utilisation"""
        subscription = Subscription(
            name="Netflix",
            price=17.99,
            billing_cycle="Monthly",
            next_billing_date=date(2024, 12, 15),
            usage_count=1
        )
        
        cost_per_use = subscription.price / subscription.usage_count
        
        assert cost_per_use == 17.99
    
    def test_cost_per_use_multiple_usage(self):
        """Test du coût par utilisation avec plusieurs utilisations"""
        subscription = Subscription(
            name="Spotify",
            price=10.99,
            billing_cycle="Monthly",
            next_billing_date=date(2024, 12, 20),
            usage_count=30
        )
        
        cost_per_use = subscription.price / subscription.usage_count
        
        assert cost_per_use == pytest.approx(0.366, rel=1e-2)
        assert cost_per_use < 1.0  # Spotify est rentable
    
    def test_cost_per_use_expensive_service(self):
        """Test d'un service cher avec peu d'utilisations"""
        subscription = Subscription(
            name="Adobe",
            price=29.99,
            billing_cycle="Monthly",
            next_billing_date=date(2024, 12, 25),
            usage_count=2
        )
        
        cost_per_use = subscription.price / subscription.usage_count
        
        assert cost_per_use == pytest.approx(14.995, rel=1e-2)
        assert cost_per_use > 5.0  # Adobe est cher par utilisation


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
                subscriptions_with_cpu.append({
                    "subscription": sub,
                    "cost_per_use": cost_per_use
                })
        
        # Trier par cost_per_use croissant (le plus rentable en premier)
        sorted_valuable = sorted(subscriptions_with_cpu, key=lambda x: x["cost_per_use"])
        
        # Spotify devrait être en premier (0.366), puis Netflix (3.598)
        assert sorted_valuable[0]["subscription"].name == "Spotify"
        assert sorted_valuable[1]["subscription"].name == "Netflix"
    
    def test_least_valuable_sorting(self, multiple_subscriptions):
        """Test du tri pour trouver les services les moins rentables"""
        subscriptions_with_cpu = []
        for sub in multiple_subscriptions:
            cost_per_use = sub.price / sub.usage_count if sub.usage_count > 0 else sub.price
            subscriptions_with_cpu.append({
                "subscription": sub,
                "cost_per_use": cost_per_use
            })
        
        # Trier : d'abord ceux à 0 usage, puis par cost_per_use décroissant
        # On utilise not() pour que False (usage_count==0) vienne en premier
        sorted_least_valuable = sorted(subscriptions_with_cpu, key=lambda x: (
            not (x["subscription"].usage_count == 0),
            -x["cost_per_use"]
        ))
        
        # Adobe devrait être en premier (0 usage), puis Netflix (le plus cher par use)
        assert sorted_least_valuable[0]["subscription"].name == "Adobe"
        assert sorted_least_valuable[0]["subscription"].usage_count == 0

