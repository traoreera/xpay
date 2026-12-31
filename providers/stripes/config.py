from typing import Any

from ..base import WebhookEvent


def as_dict(obj: Any) -> dict[str, Any]:
    """Un objet Stripe en dict ordinaire.

    Les versions récentes de stripe-python ne font plus hériter leurs objets de
    `dict` : `.get()` y lève AttributeError. Tout le code lit donc des dicts.
    """
    return obj.to_dict() if hasattr(obj, "to_dict") else dict(obj)


def period_end(sub: dict[str, Any]) -> int | None:
    """Fin de la période en cours (timestamp unix).

    Depuis l'API Stripe 2025-03-31, la période est portée par les lignes de
    l'abonnement et non plus par l'abonnement lui-même.
    """
    if sub.get("current_period_end"):
        return sub["current_period_end"]
    items = (sub.get("items") or {}).get("data") or []
    ends = [item["current_period_end"] for item in items if item.get("current_period_end")]
    return max(ends) if ends else None


def _subscription_id(stripe_type: str, obj: dict[str, Any]) -> str | None:
    if stripe_type.startswith("customer.subscription"):
        return obj.get("id")
    if obj.get("subscription"):
        return obj["subscription"]
    # Factures, API 2025-03-31 et suivantes.
    parent = (obj.get("parent") or {}).get("subscription_details") or {}
    return parent.get("subscription")


_EVENT_MAP: dict[str, str] = {
    "checkout.session.completed":        "payment.succeeded",
    "checkout.session.expired":          "payment.expired",
    "invoice.payment_failed":            "payment.failed",
    "customer.subscription.created":     "subscription.created",
    "customer.subscription.updated":     "subscription.updated",
    "customer.subscription.deleted":     "subscription.cancelled",
    "customer.subscription.paused":      "subscription.paused",
    "customer.subscription.resumed":     "subscription.resumed",
    "invoice.upcoming":                  "invoice.upcoming",
    "invoice.paid":                      "invoice.paid",
}


def _normalize_event(raw_event) -> WebhookEvent:
    """Convertit un stripe.Event en WebhookEvent normalisé."""
    raw = as_dict(raw_event)
    stripe_type: str = raw["type"]
    obj: dict[str, Any] = raw["data"]["object"]

    return WebhookEvent(
        event_type=_EVENT_MAP.get(stripe_type, stripe_type),
        provider="stripe",
        raw=raw,
        data={
            "stripe_event_type": stripe_type,
            "object_id": obj.get("id"),
            "customer_id": obj.get("customer"),
            "customer_email": (
                (obj.get("customer_details") or {}).get("email")
                or obj.get("customer_email")
            ),
            "amount": obj.get("amount_total") or obj.get("amount_paid"),
            "currency": obj.get("currency"),
            "status": obj.get("status") or obj.get("payment_status"),
            "subscription_id": _subscription_id(stripe_type, obj),
        },
    )

