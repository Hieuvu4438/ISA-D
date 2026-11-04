from typing import Literal
from pydantic import BaseModel, Field, field_validator


class StrictInput(BaseModel):
    model_config = {'extra': 'forbid', 'str_strip_whitespace': True}


class Register(StrictInput):
    email: str = Field(min_length=5, max_length=254)
    password: str = Field(min_length=10, max_length=128)
    name: str = Field(min_length=2, max_length=120)

    @field_validator('email')
    @classmethod
    def email_check(cls, value):
        value = value.lower()
        if '@' not in value or '.' not in value.split('@')[-1]:
            raise ValueError('Email không hợp lệ')
        return value


class Login(StrictInput):
    email: str = Field(max_length=254)
    password: str = Field(max_length=128)
    code: str | None = Field(default=None, max_length=6)


class Profile(StrictInput):
    name: str = Field(min_length=2, max_length=120)


class AddressInput(StrictInput):
    recipient: str = Field(min_length=2, max_length=120)
    phone: str = Field(min_length=8, max_length=30)
    line: str = Field(min_length=5, max_length=500)
    city: str = Field(min_length=2, max_length=120)


class CartInput(StrictInput):
    sku: str = Field(max_length=64)
    quantity: int = Field(ge=0, le=100)
    revision: int = Field(ge=0)


class QuoteInput(StrictInput):
    address_id: str


class CheckoutInput(StrictInput):
    address_id: str
    quote_hash: str
    revision: int
    request_key: str = Field(min_length=8, max_length=100)


class VariantInput(StrictInput):
    sku: str = Field(min_length=3, max_length=64)
    size: str = Field(min_length=1, max_length=20)
    colour: str = Field(min_length=1, max_length=40)
    price: int = Field(ge=0, le=100000000)
    active: bool = True


class ProductInput(StrictInput):
    slug: str = Field(min_length=3, max_length=160, pattern=r'^[a-z0-9-]+$')
    title: str = Field(min_length=3, max_length=160)
    description: str = Field(min_length=10, max_length=10000)
    material: str = Field(min_length=2, max_length=200)
    care: str = Field(min_length=2, max_length=2000)
    category_id: str
    size_chart_id: str | None = None
    images: list[str] = Field(default_factory=list, max_length=10)
    published: bool = False
    variants: list[VariantInput] = Field(min_length=1, max_length=100)

    @field_validator('images')
    @classmethod
    def safe_images(cls, values):
        if any(not (x.startswith('/assets/') or x.startswith('https://')) for x in values):
            raise ValueError('Chỉ chấp nhận ảnh nội bộ hoặc HTTPS')
        return values


class StockInput(StrictInput):
    sku: str
    quantity: int = Field(ge=-100000, le=100000)
    damaged: int = Field(default=0, ge=0, le=100000)
    reason: str = Field(min_length=3, max_length=200)
    reference: str = Field(min_length=5, max_length=120)


class TransitionInput(StrictInput):
    action: Literal['pack', 'dispatch', 'close_failure']
    version: int
    scans: dict[str, int] = Field(default_factory=dict)
    evidence: str = Field(default='', max_length=1000)


class ReturnItemInput(StrictInput):
    order_line_id: str
    quantity: int = Field(ge=1, le=100)
    replacement_sku: str | None = None


class ReturnInput(StrictInput):
    request_key: str = Field(min_length=8, max_length=100)
    reason: str = Field(min_length=5, max_length=1000)
    remedy: Literal['refund', 'exchange']
    lines: list[ReturnItemInput] = Field(min_length=1, max_length=100)


class DecisionInput(StrictInput):
    approved: bool
    reason: str = Field(min_length=3, max_length=1000)


class InspectInput(StrictInput):
    return_line_id: str
    receipt_ref: str = Field(min_length=5, max_length=120)
    received: int = Field(ge=1, le=100)
    accepted: int = Field(ge=0, le=100)
    saleable: int = Field(ge=0, le=100)


class RemedyInput(StrictInput):
    remedy: Literal['refund', 'withdraw']


class RefundInput(StrictInput):
    return_id: str
    request_key: str = Field(min_length=8, max_length=100)


class CarrierEventInput(StrictInput):
    event_id: str = Field(min_length=5, max_length=160)
    tracking_ref: str
    status: Literal['InTransit', 'Delivered', 'DeliveryFailed', 'ReturnedToSender']
    occurred_at: int


class CarrierReceiptInput(StrictInput):
    receipt_ref: str = Field(min_length=5, max_length=120)
    quantities: dict[str, int]
    damaged: dict[str, int] = Field(default_factory=dict)


class ReviewInput(StrictInput):
    order_id: str
    product_id: str
    rating: int = Field(ge=1, le=5)
    text: str = Field(min_length=5, max_length=2000)


class StaffInput(Register):
    roles: list[str] = Field(min_length=1)


class AccessInput(StrictInput):
    active: bool
    roles: list[str] = Field(min_length=1)


class AskInput(StrictInput):
    question: str = Field(min_length=3, max_length=1000)
    product_id: str | None = None


class FeedbackInput(StrictInput):
    feature: Literal['search', 'recommendation', 'advice']
    helpful: bool
    index_id: str | None = None
