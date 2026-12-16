"""L3 Application Port Layer — Repository & UnitOfWork Interfaces (Dependency Inversion Principle)."""
from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime

from atelier.domain.aftersales_ai import (
    Inspection,
    OutboxCommand,
    PolicyDocument,
    ReturnRemedy,
    ReturnRequest,
    Review,
)
from atelier.domain.catalogue import Product, ProductVariant, SizeChart
from atelier.domain.commerce import Cart, Order, Voucher, VoucherRedemption
from atelier.domain.identity import Account, Address, SessionToken
from atelier.domain.inventory import InventoryBalance, StockReservation
from atelier.domain.payment_fulfilment import Payment, Shipment


class IAccountRepository(ABC):
    """<<interface>> Port for Account, Address, and Session persistence."""

    @abstractmethod
    def find_by_email(self, email: str) -> Account | None: ...

    @abstractmethod
    def find_by_id(self, account_id: int) -> Account | None: ...

    @abstractmethod
    def save_account(self, acc: Account) -> Account: ...

    @abstractmethod
    def save_session(self, tok: SessionToken) -> SessionToken: ...

    @abstractmethod
    def save_address(self, addr: Address) -> Address: ...

    @abstractmethod
    def find_address(self, address_id: int) -> Address | None: ...


class ICatalogueRepository(ABC):
    """<<interface>> Port for Fashion Catalogue, Variants, SizeCharts, and Policies."""

    @abstractmethod
    def find_eligible_products(self, category_slug: str | None = None, size_label: str | None = None) -> list[Product]: ...

    @abstractmethod
    def find_variant_by_sku(self, sku: str) -> ProductVariant | None: ...

    @abstractmethod
    def save_product(self, prod: Product) -> Product: ...

    @abstractmethod
    def save_size_chart(self, chart: SizeChart) -> SizeChart: ...

    @abstractmethod
    def list_published_policies(self) -> list[PolicyDocument]: ...

    @abstractmethod
    def save_policy(self, doc: PolicyDocument) -> PolicyDocument: ...


class ICartOrderRepository(ABC):
    """<<interface>> Port for Cart, Voucher, InventoryBalance, Order, Payment, Shipment, and Returns."""

    @abstractmethod
    def find_cart_by_customer(self, customer_id: int) -> Cart: ...

    @abstractmethod
    def save_cart(self, cart: Cart) -> Cart: ...

    @abstractmethod
    def find_voucher_by_code(self, code: str) -> Voucher | None: ...

    @abstractmethod
    def save_voucher(self, voucher: Voucher) -> Voucher: ...

    @abstractmethod
    def has_customer_redeemed_voucher(self, customer_id: int, voucher_id: int) -> bool: ...

    @abstractmethod
    def save_redemption(self, redemption: VoucherRedemption) -> VoucherRedemption: ...

    @abstractmethod
    def lock_balances_sorted(self, skus: list[str]) -> list[InventoryBalance]: ...

    @abstractmethod
    def save_balance(self, balance: InventoryBalance) -> InventoryBalance: ...

    @abstractmethod
    def save_reservation(self, res: StockReservation) -> StockReservation: ...

    @abstractmethod
    def find_reservations_for_order(self, order_id: int) -> list[StockReservation]: ...

    @abstractmethod
    def find_expired_active_reservations(self, now: datetime) -> list[StockReservation]: ...

    @abstractmethod
    def find_order_by_key(self, customer_id: int, request_key: str) -> Order | None: ...

    @abstractmethod
    def find_order_by_id(self, order_id: int) -> Order | None: ...

    @abstractmethod
    def save_order(self, order: Order) -> Order: ...

    @abstractmethod
    def save_payment(self, payment: Payment) -> Payment: ...

    @abstractmethod
    def find_payment_by_order(self, order_id: int) -> Payment | None: ...

    @abstractmethod
    def save_shipment(self, shipment: Shipment) -> Shipment: ...

    @abstractmethod
    def save_return_request(self, req: ReturnRequest) -> ReturnRequest: ...

    @abstractmethod
    def find_return_by_id(self, return_id: int) -> ReturnRequest | None: ...

    @abstractmethod
    def save_inspection(self, insp: Inspection) -> Inspection: ...

    @abstractmethod
    def save_remedy(self, remedy: ReturnRemedy) -> ReturnRemedy: ...

    @abstractmethod
    def total_refunded_for_order(self, order_id: int) -> str: ...

    @abstractmethod
    def save_review(self, review: Review) -> Review: ...


class IUnitOfWork(ABC):
    """<<interface>> Transactional boundary + Outbox enqueueing port."""

    @abstractmethod
    def begin(self) -> None: ...

    @abstractmethod
    def commit(self) -> None: ...

    @abstractmethod
    def rollback(self) -> None: ...

    @abstractmethod
    def enqueue_outbox(self, cmd: OutboxCommand) -> OutboxCommand: ...

    @abstractmethod
    def list_outbox(self) -> list[OutboxCommand]: ...
