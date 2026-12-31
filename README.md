# xpay

Extension XCore de paiement **Stripe** : paiements uniques, abonnements, portail
client et vérification des webhooks. Elle est requise par le plugin `xpayproxy`.

## Configuration

```yaml
services:
  extensions:
    xpay:
      module: extensions.xpay.service:PayProvider
      config:
        secret_key: ${STRIPE_SECRET_KEY}
        publishable_key: ${STRIPE_PUBLISHABLE_KEY}
        webhook_secret: ${STRIPE_WEBHOOK_SECRET}
        domain: https://mon-app.com   # base des URL de retour
```

Sans `secret_key`, ou si Stripe est injoignable au démarrage, l'application démarre
quand même : le paiement est désactivé et chaque appel lève une erreur explicite.

## Utilisation depuis un plugin

```python
xpay = self.get_service("ext.xpay")

result = await xpay.checkout("prod_xxx", success_path="/merci", metadata={"commande": "42"})
# result.url : page de paiement Stripe

status = await xpay.verify(session_id)      # status.paid, status.amount (centimes), status.metadata
```

Le détail des méthodes et l'exemple de webhook sont dans [INTEGRATION.md](INTEGRATION.md).

## Structure

```
xpay/
├── service.yaml            # Manifeste de l'extension
├── service.py              # PayProvider (BaseService), point d'entrée
└── providers/
    ├── base.py             # PaymentProvider, contrat commun
    └── stripes/            # StripeProvider
```
