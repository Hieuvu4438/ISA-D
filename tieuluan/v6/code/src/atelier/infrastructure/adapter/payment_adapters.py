"""L4 Infrastructure Adapters — StripePaymentAdapter & VnPayGatewayAdapter realizing IPaymentGateway."""
from __future__ import annotations

import hashlib
import hmac

from atelier.application.port.gateways import IPaymentGateway
from atelier.domain.aftersales_ai import RefundRemedy
from atelier.domain.commerce import Order
from atelier.domain.payment_fulfilment import Payment


class StripePaymentAdapter(IPaymentGateway):
    """Concrete Stripe adapter with HMAC-SHA256 webhook signature verification."""

    def __init__(self, webhook_secret: str = "whsec_atelier_v6_core") -> None:
        self._secret = webhook_secret

    def sign_payload(self, raw_payload: str) -> str:
        return hmac.new(self._secret.encode("utf-8"), raw_payload.encode("utf-8"), hashlib.sha256).hexdigest()

    def create_session(self, payment: Payment, order: Order) -> str:
        return f"https://checkout.stripe.test/pay/{order.order_number}?idem={payment.idempotency_key}"

    def execute_refund(self, refund: RefundRemedy) -> str:
        return f"re_stripe_{refund.operation_key}"

    def verify_webhook(self, raw_payload: str, signature: str) -> bool:
        expected = self.sign_payload(raw_payload)
        return hmac.compare_digest(expected, signature)


class VnPayGatewayAdapter(IPaymentGateway):
    """Concrete VNPay adapter with SHA-512 secure-hash verification."""

    def __init__(self, hash_secret: str = "vnpay_atelier_v6_secret") -> None:
        self._secret = hash_secret

    def sign_payload(self, raw_payload: str) -> str:
        return hmac.new(self._secret.encode("utf-8"), raw_payload.encode("utf-8"), hashlib.sha512).hexdigest()

    def create_session(self, payment: Payment, order: Order) -> str:
        return f"https://sandbox.vnpayment.vn/paymentv2/vpcpay.html?vnp_TxnRef={order.order_number}"

    def execute_refund(self, refund: RefundRemedy) -> str:
        return f"vnp_ref_{refund.operation_key}"

    def verify_webhook(self, raw_payload: str, signature: str) -> bool:
        expected = self.sign_payload(raw_payload)
        return hmac.compare_digest(expected, signature)
