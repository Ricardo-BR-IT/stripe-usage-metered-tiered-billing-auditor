# Stripe Usage-Metered Tiered-Billing Auditor (STRIPE)

Automates the reconciliation of high-volume usage-based billing by cross-referencing raw event logs against Stripe Metered Billing API to detect under-billing gaps and rounding discrepancies in tiered pricing models.

- **Live Cloud Console & OAuth Install:** https://www.cronorio.com.br/platform-hub/apps/stripe/stripe-usage-metered-tiered-billing-auditor
- **REST Execution Endpoint:** `https://www.cronorio.com.br/platform-hub/api/stripe/stripe-usage-metered-tiered-billing-auditor/execute`
- **Webhook Receiver:** `https://www.cronorio.com.br/platform-hub/webhooks/stripe/stripe-usage-metered-tiered-billing-auditor`
- **Commercial License (Stripe / PIX):** https://www.cronorio.com.br/venture-studio/apps/stripe-usage-metered-tiered-billing-auditor/checkout.php?plan=Pro&amount=79

## Run Tests Locally
```bash
pytest test_handler.py -v
```
