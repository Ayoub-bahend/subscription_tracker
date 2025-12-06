"""
Script de renouvellement automatique des abonnements.
À exécuter quotidiennement (via cron) pour réinitialiser les compteurs mensuels.
"""

import os
from datetime import date
import pendulum
from sqlmodel import Session, select, create_engine
from models import Subscription

# Chemin vers la base de données
# En production Docker, utiliser /app/data, sinon le répertoire local
if os.path.exists("/app/data"):
    DB_PATH = "/app/data/subscriptions.db"
else:
    DB_PATH = os.path.join(os.path.dirname(__file__), "subscriptions.db")

# engine est utilisé par les tests (mock), ne pas renommer
engine = create_engine(f"sqlite:///{DB_PATH}")


def renew_subscriptions():
    """Réinitialise les compteurs d'utilisation et met à jour les dates de facturation"""
    today = pendulum.now().date()
    with Session(engine) as session:
        subscriptions = session.exec(select(Subscription)).all()
        renewed_count = 0
        for subscription in subscriptions:
            # Convertir la date Python en objet Pendulum
            # next_billing_date est un objet date Python (pas datetime)
            next_billing = pendulum.date(
                subscription.next_billing_date.year,
                subscription.next_billing_date.month,
                subscription.next_billing_date.day,
            )

            # Si la date de facturation est passée ou aujourd'hui
            if next_billing <= today:
                # Archivage : on pourrait sauvegarder usage_count dans une table d'historique
                # Pour l'instant, on réinitialise simplement
                subscription.usage_count = 0

                # Mettre à jour la date de prochain paiement
                if subscription.billing_cycle == "Monthly":
                    new_date = next_billing.add(months=1)
                    subscription.next_billing_date = date(
                        new_date.year, new_date.month, new_date.day
                    )
                elif subscription.billing_cycle == "Yearly":
                    new_date = next_billing.add(years=1)
                    subscription.next_billing_date = date(
                        new_date.year, new_date.month, new_date.day
                    )

                session.add(subscription)
                renewed_count += 1

        session.commit()
        print(f"Renouvellement effectué pour {renewed_count} abonnement(s)")


if __name__ == "__main__":
    renew_subscriptions()
