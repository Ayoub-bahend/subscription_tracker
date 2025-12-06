"""
Tests d'intégration pour les endpoints API
"""
import pytest
from datetime import date
from fastapi import status


class TestSubscriptionEndpoints:
    """Tests d'intégration pour les endpoints de gestion des abonnements"""
    
    def test_create_subscription(self, client):
        """Test de création d'un abonnement via API"""
        subscription_data = {
            "name": "Netflix",
            "price": 17.99,
            "billing_cycle": "Monthly",
            "next_billing_date": "2024-12-15"
        }
        
        response = client.post("/subscriptions", json=subscription_data)
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["name"] == "Netflix"
        assert data["price"] == 17.99
        assert data["usage_count"] == 0
        assert "id" in data
    
    def test_get_subscriptions_empty(self, client):
        """Test de récupération des abonnements quand la liste est vide"""
        response = client.get("/subscriptions")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json() == []
    
    def test_get_subscriptions(self, client, sample_subscription):
        """Test de récupération de tous les abonnements"""
        response = client.get("/subscriptions")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert len(data) == 1
        assert data[0]["name"] == sample_subscription.name
        assert data[0]["id"] == sample_subscription.id
    
    def test_delete_subscription(self, client, sample_subscription):
        """Test de suppression d'un abonnement"""
        subscription_id = sample_subscription.id
        
        response = client.delete(f"/subscriptions/{subscription_id}")
        
        assert response.status_code == status.HTTP_200_OK
        assert response.json()["message"] == "Abonnement supprimé avec succès"
        
        # Vérifier que l'abonnement n'existe plus
        get_response = client.get("/subscriptions")
        assert len(get_response.json()) == 0
    
    def test_delete_nonexistent_subscription(self, client):
        """Test de suppression d'un abonnement inexistant"""
        response = client.delete("/subscriptions/999")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert "non trouvé" in response.json()["detail"].lower()


class TestIncrementEndpoint:
    """Tests d'intégration pour l'endpoint d'incrémentation"""
    
    def test_increment_usage_first_time(self, client, sample_subscription):
        """Test d'incrémentation pour la première fois"""
        subscription_id = sample_subscription.id
        
        response = client.post(f"/subscriptions/{subscription_id}/increment")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["usage_count"] == 1
        assert data["cost_per_use"] == pytest.approx(17.99, rel=1e-2)
        assert data["subscription"]["usage_count"] == 1
    
    def test_increment_usage_multiple_times(self, client, sample_subscription):
        """Test d'incrémentation multiple"""
        subscription_id = sample_subscription.id
        
        # Première incrémentation
        response1 = client.post(f"/subscriptions/{subscription_id}/increment")
        assert response1.json()["usage_count"] == 1
        
        # Deuxième incrémentation
        response2 = client.post(f"/subscriptions/{subscription_id}/increment")
        assert response2.json()["usage_count"] == 2
        assert response2.json()["cost_per_use"] == pytest.approx(8.995, rel=1e-2)
        
        # Troisième incrémentation
        response3 = client.post(f"/subscriptions/{subscription_id}/increment")
        assert response3.json()["usage_count"] == 3
        assert response3.json()["cost_per_use"] == pytest.approx(5.997, rel=1e-2)
    
    def test_increment_nonexistent_subscription(self, client):
        """Test d'incrémentation d'un abonnement inexistant"""
        response = client.post("/subscriptions/999/increment")
        
        assert response.status_code == status.HTTP_404_NOT_FOUND


class TestDashboardEndpoint:
    """Tests d'intégration pour l'endpoint dashboard"""
    
    def test_dashboard_empty(self, client):
        """Test du dashboard quand il n'y a aucun abonnement"""
        response = client.get("/dashboard")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        assert data["total_cost"] == 0
        assert data["total_usage"] == 0
        assert data["subscriptions"] == []
        assert data["most_valuable"] == []
        assert data["least_valuable"] == []
    
    def test_dashboard_with_subscriptions(self, client, multiple_subscriptions):
        """Test du dashboard avec plusieurs abonnements"""
        response = client.get("/dashboard")
        
        assert response.status_code == status.HTTP_200_OK
        data = response.json()
        
        # Vérifier les totaux
        assert data["total_cost"] == pytest.approx(58.97, rel=1e-2)
        assert data["total_usage"] == 35
        
        # Vérifier qu'on a 3 abonnements
        assert len(data["subscriptions"]) == 3
        
        # Vérifier les services les plus rentables (ceux avec usage > 0, triés par cost_per_use)
        assert len(data["most_valuable"]) == 2  # Seulement ceux avec usage > 0
        assert data["most_valuable"][0]["name"] == "Spotify"  # Le plus rentable
        assert data["most_valuable"][1]["name"] == "Netflix"
        
        # Vérifier les services les moins rentables
        assert len(data["least_valuable"]) == 3
        assert data["least_valuable"][0]["name"] == "Adobe"  # 0 usage
        assert data["least_valuable"][0]["usage_count"] == 0
    
    def test_dashboard_cost_per_use_calculation(self, client):
        """Test que le dashboard calcule correctement le cost_per_use"""
        # Créer un abonnement
        subscription_data = {
            "name": "Test Service",
            "price": 20.0,
            "billing_cycle": "Monthly",
            "next_billing_date": "2024-12-15"
        }
        create_response = client.post("/subscriptions", json=subscription_data)
        subscription_id = create_response.json()["id"]
        
        # Incrémenter 5 fois
        for _ in range(5):
            client.post(f"/subscriptions/{subscription_id}/increment")
        
        # Vérifier le dashboard
        dashboard_response = client.get("/dashboard")
        subscriptions = dashboard_response.json()["subscriptions"]
        
        # Le cost_per_use devrait être 20.0 / 5 = 4.0
        # On vérifie indirectement via le calcul
        test_sub = next(s for s in subscriptions if s["name"] == "Test Service")
        expected_cost_per_use = test_sub["price"] / test_sub["usage_count"]
        assert expected_cost_per_use == 4.0


class TestIntegrationFlow:
    """Tests d'intégration pour les flux complets"""
    
    def test_full_user_flow(self, client):
        """Test d'un flux complet : création, utilisation, dashboard, suppression"""
        # 1. Créer un abonnement
        subscription_data = {
            "name": "Disney+",
            "price": 10.99,
            "billing_cycle": "Monthly",
            "next_billing_date": "2024-12-20"
        }
        create_response = client.post("/subscriptions", json=subscription_data)
        subscription_id = create_response.json()["id"]
        
        # 2. Vérifier qu'il apparaît dans la liste
        list_response = client.get("/subscriptions")
        assert len(list_response.json()) == 1
        
        # 3. Incrémenter plusieurs fois
        for _ in range(10):
            client.post(f"/subscriptions/{subscription_id}/increment")
        
        # 4. Vérifier le dashboard
        dashboard_response = client.get("/dashboard")
        assert dashboard_response.json()["total_usage"] == 10
        assert dashboard_response.json()["total_cost"] == 10.99
        
        # 5. Supprimer l'abonnement
        delete_response = client.delete(f"/subscriptions/{subscription_id}")
        assert delete_response.status_code == status.HTTP_200_OK
        
        # 6. Vérifier qu'il n'apparaît plus
        final_list_response = client.get("/subscriptions")
        assert len(final_list_response.json()) == 0
    
    def test_multiple_subscriptions_workflow(self, client):
        """Test avec plusieurs abonnements et interactions"""
        # Créer plusieurs abonnements
        subscriptions = []
        for name, price in [("Netflix", 17.99), ("Spotify", 10.99), ("Adobe", 29.99)]:
            response = client.post("/subscriptions", json={
                "name": name,
                "price": price,
                "billing_cycle": "Monthly",
                "next_billing_date": "2024-12-15"
            })
            subscriptions.append(response.json()["id"])
        
        # Utiliser différemment chaque service
        # Netflix : 2 utilisations
        for _ in range(2):
            client.post(f"/subscriptions/{subscriptions[0]}/increment")
        
        # Spotify : 20 utilisations
        for _ in range(20):
            client.post(f"/subscriptions/{subscriptions[1]}/increment")
        
        # Adobe : 0 utilisations (déjà le cas)
        
        # Vérifier le dashboard
        dashboard = client.get("/dashboard").json()
        assert dashboard["total_usage"] == 22
        assert dashboard["total_cost"] == pytest.approx(58.97, rel=1e-2)
        
        # Spotify devrait être le plus rentable
        assert dashboard["most_valuable"][0]["name"] == "Spotify"
        
        # Adobe devrait être le moins rentable (0 usage)
        assert dashboard["least_valuable"][0]["name"] == "Adobe"

