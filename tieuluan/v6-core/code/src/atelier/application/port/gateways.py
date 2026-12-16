"""L3 Application Port Layer — External Provider & Multimodal AI Gateway Interfaces."""
from __future__ import annotations

from abc import ABC, abstractmethod

from atelier.application.dto.contracts import AdviceResponseDTO, SearchQueryDTO
from atelier.domain.aftersales_ai import PolicyDocument, RefundRemedy
from atelier.domain.commerce import Order
from atelier.domain.payment_fulfilment import Payment


class IPaymentGateway(ABC):
    """<<interface>> External payment provider abstraction (Stripe / VNPay)."""

    @abstractmethod
    def create_session(self, payment: Payment, order: Order) -> str: ...

    @abstractmethod
    def execute_refund(self, refund: RefundRemedy) -> str: ...

    @abstractmethod
    def verify_webhook(self, raw_payload: str, signature: str) -> bool: ...


class IMultimodalSearchEngine(ABC):
    """<<interface>> Multimodal fashion discovery & grounded RAG advice port."""

    @abstractmethod
    def encode_text_image(self, query: SearchQueryDTO) -> list[float]: ...

    @abstractmethod
    def transcribe_voice(self, audio: bytes) -> str: ...

    @abstractmethod
    def answer_grounded(self, question: str, docs: list[PolicyDocument]) -> AdviceResponseDTO: ...
