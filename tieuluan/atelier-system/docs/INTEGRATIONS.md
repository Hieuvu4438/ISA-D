# Optional integration contracts

| Feature | Implementation | Required configuration | Status without configuration |
|---|---|---|---|
| Hosted payment | `app/adapters.py:StripePayment`, Checkout Sessions, stable Idempotency-Key | `PAYMENT_PROVIDER=stripe`, `STRIPE_SECRET_KEY`, `STRIPE_WEBHOOK_SECRET` | Local mock payment |
| Payment events | `/api/webhooks/stripe`, raw body HMAC-SHA256, 5-minute timestamp tolerance, unique inbox event | Stripe endpoint registration for Checkout completion/async events and refund events | Local capture event endpoint in development |
| Reconciliation | Read authoritative Checkout Session, enqueue capture only if paid | Stripe secret | Mock returns no unobserved capture |
| Refunds | Resolve PaymentIntent from Session, request refund with stable operation key; track pending/succeeded separately | Stripe secret and events | Mock refund worker completes without real money |
| Shipping and exchange shipping | `register_shipment` sends recipient snapshot and exact SKU lines with Idempotency-Key | `CARRIER_API_URL`, `CARRIER_API_KEY` | Deterministic mock tracking reference |
| Carrier updates | `/api/webhooks/carrier`; header `X-Carrier-Signature` = lowercase hex HMAC-SHA256 of original body | `CARRIER_WEBHOOK_SECRET` | Staff-only development event endpoint |
| Email | TLS SMTP; in-app inbox always retained | `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`, `SMTP_FROM` | In-app notices only |
| Neural text | multilingual MiniLM sentence embeddings, eligibility checked after ranking | `AI_NEURAL_ENABLED=true`; install requirements-ai; download model | TF–IDF, LSA and hybrid remain available |
| Image search | CLIP image embeddings over approved local catalogue images; validated uploaded image in memory | Same optional dependencies/model download | Explicit unavailable response, typed search retained |
| Voice | PhoWhisper-small, WAV/FLAC ≤30 seconds, transcript confirmation before search | Same optional dependencies/model download | Explicit unavailable response, typed search retained |
| Generated advice | OpenAI-compatible HTTP chat-completions adapter; approved public evidence only; no tools or mutation endpoints | `LLM_BASE_URL`, `LLM_API_KEY`, `LLM_MODEL` | Extract approved policy passages or human handoff |

Generic carrier contract: `POST {CARRIER_API_URL}/shipments` with `{reference, recipient, lines}` returns `{tracking_ref}`. An actual vendor-specific translation and its delivery-status mapping must be validated against the chosen provider before enabling it. API keys are sent as Bearer headers. The backend refuses mock payment/carrier fallback in production.

Example carrier event body:

```json
{"event_id":"provider-event-123","tracking_ref":"TRACK-123","status":"Delivered","occurred_at":1792594800}
```

Allowed statuses: InTransit, Delivered, DeliveryFailed, ReturnedToSender. Receipt is acknowledged after durable inbox persistence, then processed by worker. Unknown references become exceptions. Delivered cannot regress to an older transit/failure event. Permanent non-delivery closure still needs Customer Service authorisation; stock restoration still needs a unique physical receipt.

External calls use bounded timeouts. Errors preserve commands for retry/exception review. A lost response is retried using the same operation key. Local caps/locks remain required regardless of provider idempotency. Email transport may deliver duplicates after a crash; this never repeats stock or financial effects.

Sources used for adapter patterns: [Stripe webhooks](https://docs.stripe.com/webhooks), [Stripe idempotency](https://docs.stripe.com/api/idempotent_requests), [Sentence Transformers models](https://sbert.net/docs/sentence_transformer/pretrained_models.html), [PhoWhisper-small](https://huggingface.co/vinai/PhoWhisper-small), [CLIP paper](https://arxiv.org/abs/2103.00020). Candidate-model quality must be evaluated with merchant data; enabling a model does not establish accuracy.
