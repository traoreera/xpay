# Intégration — xpay

La déclaration dans `integration.yaml` est décrite dans le [README](README.md).

## Méthodes de `ext.xpay`

| Méthode | Rôle |
|---|---|
| `checkout(product_id, success_path, cancel_path, metadata)` | Paiement unique, au prix par défaut du produit Stripe |
| `verify(session_id)` | État d'un paiement au retour de Stripe |
| `subcribe(price_id, customer_email, success_path, cancel_path, metadata)` | Ouvre un abonnement |
| `unsubcribe(id, imediatly=False)` | Résilie, à la fin de la période par défaut |
| `subscription(customer_email)` | Abonnement actif d'un client (`ValueError` si aucun) |
| `price(price_id)` | Montant, devise et périodicité réels d'un tarif |
| `list_catalog()` | Produits Stripe actifs (100 au plus) |
| `portal(customer_email, return_path)` | URL du portail client Stripe |
| `webhook(payload, signature)` | Vérifie la signature et normalise l'événement |

Les noms `subcribe`, `unsubcribe` et `imediatly` sont ceux du code : ils sont
conservés pour rester compatibles avec `xpayproxy`.

## Webhook

```python
from fastapi import HTTPException, Request

@self.app.post("/stripe/webhook")
async def stripe_webhook(request: Request):
    try:
        event = xpay.webhook(await request.body(), request.headers.get("stripe-signature", ""))
    except Exception:
        raise HTTPException(status_code=400, detail="Signature invalide")
    if event.event_type == "payment.succeeded":
        ...
    return {"ok": True}
```

Événements normalisés : `payment.succeeded`, `payment.failed`, `payment.expired`,
`subscription.created`, `subscription.updated`, `subscription.cancelled`,
`subscription.paused`, `subscription.resumed`, `invoice.upcoming`, `invoice.paid`.

## URL de retour

Stripe n'accepte que `http(s)`. Un chemin (`/merci`) est joint à `domain` ; une URL
complète est utilisée telle quelle. Pour un lien `app://`, passez par une page https.
