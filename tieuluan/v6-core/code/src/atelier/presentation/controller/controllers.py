"""L1 Presentation Layer — 6 Core Controllers strictly calling L2 Services (ZERO imports from L3/L4!)."""
from __future__ import annotations

from datetime import datetime

from atelier.application.dto.contracts import (
    AdviceResponseDTO,
    CheckoutQuoteDTO,
    PlaceOrderCommand,
    Principal,
    SearchQueryDTO,
)
from atelier.application.service.ai_discovery_advice_service import AIDiscoveryAdviceService
from atelier.application.service.auth_account_service import AuthAccountService
from atelier.application.service.catalogue_merchandising_service import CatalogueMerchandisingService
from atelier.application.service.checkout_order_service import CheckoutOrderService
from atelier.application.service.payment_reconciliation_service import PaymentReconciliationService
from atelier.application.service.return_remedy_service import ReturnRemedyService
from atelier.domain.aftersales_ai import ExchangeRemedy, Inspection, RefundRemedy, ReturnRequest, Review
from atelier.domain.catalogue import Product, SizeChart
from atelier.domain.commerce import Cart, Order
from atelier.domain.identity import Address, Customer, SessionToken
from atelier.domain.payment_fulfilment import Payment
from atelier.domain.value_objects import Money


class AuthController:
    """Col 1 Controller — Registration, Login/MFA, Address Book."""

    def __init__(self, svc: AuthAccountService) -> None:
        self._svc = svc

    def register(self, email: str, pw: str, full_name: str = "", phone: str = "") -> Customer:
        return self._svc.register_customer(email, pw, full_name=full_name, phone=phone)

    def login(self, email: str, pw: str, totp_code: str | None = None) -> tuple[Principal, SessionToken]:
        return self._svc.authenticate(email, pw, totp_code=totp_code)

    def manage_address(self, principal: Principal, dto: Address) -> Address:
        return self._svc.save_address(principal.account_id, dto)


class CatalogueController:
    """Col 2 Controller — Eligible Product Browsing, Merchandising, Size Charts."""

    def __init__(self, svc: CatalogueMerchandisingService) -> None:
        self._svc = svc

    def list_products(self, category_slug: str | None = None, size_label: str | None = None) -> list[Product]:
        return self._svc.browse_eligible(category_slug=category_slug, size_label=size_label)

    def save_product(self, principal: Principal, dto: Product) -> Product:
        return self._svc.publish_product(dto, principal)

    def manage_size_chart(self, principal: Principal, chart: SizeChart) -> SizeChart:
        return self._svc.save_size_chart(chart, principal)


class CheckoutController:
    """Col 3 Controller — Cart, Checkout Quote, Atomic Order Placement, Cancellation."""

    def __init__(self, svc: CheckoutOrderService) -> None:
        self._svc = svc

    def update_cart_line(self, principal: Principal, sku: str, qty: int) -> Cart:
        return self._svc.update_cart_line(principal.account_id, sku, qty)

    def request_quote(
        self, principal: Principal, addr_id: int, voucher_code: str | None = None, now: datetime | None = None
    ) -> CheckoutQuoteDTO:
        return self._svc.build_quote(principal.account_id, addr_id, voucher_code=voucher_code, now=now)

    def place_order(self, principal: Principal, cmd: PlaceOrderCommand, now: datetime | None = None) -> Order:
        return self._svc.place_order_atomic(principal.account_id, cmd, now=now)

    def cancel_order(self, principal: Principal, order_id: int) -> Order:
        return self._svc.cancel_order(order_id, principal.account_id)


class PaymentWebhookController:
    """Col 4 Controller — Verified Payment Provider Webhooks & Late-Capture Compensation."""

    def __init__(self, svc: PaymentReconciliationService) -> None:
        self._svc = svc

    def handle_stripe_webhook(self, raw_payload: str, signature: str) -> Payment:
        return self._svc.apply_verified_webhook(raw_payload, signature)


class AfterSalesController:
    """Col 5 Controller — Returns, Warehouse Inspections, Equal-Price Exchange, Capped Refunds, Verified Reviews."""

    def __init__(self, svc: ReturnRemedyService) -> None:
        self._svc = svc

    def request_return(
        self, principal: Principal, order_id: int, order_line_id: int, qty: int, reason_code: str, now: datetime | None = None
    ) -> ReturnRequest:
        return self._svc.submit_return(principal.account_id, order_id, order_line_id, qty, reason_code, now=now)

    def inspect_return(
        self, principal: Principal, return_id: int, return_line_id: int, received_qty: int, saleable_qty: int, note: str = ""
    ) -> Inspection:
        return self._svc.inspect_return(return_id, return_line_id, principal.account_id, received_qty, saleable_qty, note)

    def issue_exchange(self, return_id: int, replacement_sku: str, operation_key: str) -> ExchangeRemedy:
        return self._svc.allocate_exchange(return_id, replacement_sku, operation_key)

    def issue_refund(self, return_id: int, amount: Money, operation_key: str) -> RefundRemedy:
        return self._svc.commit_refund(return_id, amount, operation_key)

    def submit_review(self, principal: Principal, order_id: int, order_line_id: int, rating: int, comment: str) -> Review:
        return self._svc.submit_verified_review(principal.account_id, order_id, order_line_id, rating, comment)


class AIAdvisorController:
    """Col 6 Controller — Multimodal Fashion Search & Grounded RAG Policy Advice."""

    def __init__(self, svc: AIDiscoveryAdviceService) -> None:
        self._svc = svc

    def search_multimodal(self, query: SearchQueryDTO) -> list[Product]:
        return self._svc.hybrid_search(query)

    def ask_policy_advice(self, question: str) -> AdviceResponseDTO:
        return self._svc.answer_policy_question(question)
