"""Test d'intégration : une commande envoyée à l'API peut être relue."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_flux_complet_post_puis_get():
    commande = {
        "order_id": "ORD-1",
        "customer_id": "C-1",
        "items": [
            {"sku": "S", "qty": 2, "unit_price": 10.0}
        ],
    }

    # Envoyer la commande à l'API
    reponse = client.post("/orders", json=commande)

    assert reponse.status_code == 201

    # Relire la commande
    reponse_get = client.get("/orders/ORD-1")

    assert reponse_get.status_code == 200

    # Vérifier le total
    assert reponse_get.json()["total"] == 20.0