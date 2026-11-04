import time
import uuid
from sqlalchemy import Boolean, CheckConstraint, Column, ForeignKey, Integer, JSON, String, Text, UniqueConstraint
from .db import Base


def uid():
    return uuid.uuid4().hex


def now():
    return int(time.time())


class Identity:
    id = Column(String(32), primary_key=True, default=uid)
    created_at = Column(Integer, default=now, nullable=False)


class User(Identity, Base):
    __tablename__ = 'users'
    email = Column(String(254), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    password_hash = Column(Text, nullable=False)
    roles = Column(JSON, nullable=False, default=lambda: ['customer'])
    active = Column(Boolean, default=True, nullable=False)
    totp_secret = Column(String(64), nullable=True)
    pending_totp_secret = Column(String(64), nullable=True)
    last_totp_counter = Column(Integer, nullable=True)
    cart_revision = Column(Integer, default=0, nullable=False)


class SessionToken(Identity, Base):
    __tablename__ = 'sessions'
    token_hash = Column(String(64), unique=True, nullable=False)
    user_id = Column(ForeignKey('users.id'), nullable=False, index=True)
    csrf = Column(String(64), nullable=False)
    expires_at = Column(Integer, nullable=False)
    mfa_verified = Column(Boolean, default=False, nullable=False)


class LoginAttempt(Identity, Base):
    __tablename__ = 'login_attempts'
    key = Column(String(64), index=True, nullable=False)


class Address(Identity, Base):
    __tablename__ = 'addresses'
    user_id = Column(ForeignKey('users.id'), index=True, nullable=False)
    recipient = Column(String(120), nullable=False)
    phone = Column(String(30), nullable=False)
    line = Column(String(500), nullable=False)
    city = Column(String(120), nullable=False)


class Category(Identity, Base):
    __tablename__ = 'categories'
    name = Column(String(120), unique=True, nullable=False)


class SizeChart(Identity, Base):
    __tablename__ = 'size_charts'
    name = Column(String(120), nullable=False)
    version = Column(Integer, nullable=False, default=1)
    measurements = Column(JSON, nullable=False)


class Product(Identity, Base):
    __tablename__ = 'products'
    slug = Column(String(160), unique=True, nullable=False)
    title = Column(String(160), nullable=False)
    category_id = Column(ForeignKey('categories.id'), nullable=False)
    size_chart_id = Column(ForeignKey('size_charts.id'))
    description = Column(Text, nullable=False)
    material = Column(String(200), nullable=False)
    care = Column(Text, nullable=False)
    images = Column(JSON, default=list, nullable=False)
    published = Column(Boolean, default=False, nullable=False)
    revision = Column(Integer, default=1, nullable=False)


class Variant(Base):
    __tablename__ = 'variants'
    sku = Column(String(64), primary_key=True)
    product_id = Column(ForeignKey('products.id'), nullable=False, index=True)
    size = Column(String(20), nullable=False)
    colour = Column(String(40), nullable=False)
    price = Column(Integer, nullable=False)
    active = Column(Boolean, default=True, nullable=False)
    __table_args__ = (UniqueConstraint('product_id', 'size', 'colour'), CheckConstraint('price >= 0'))


class Inventory(Base):
    __tablename__ = 'inventory'
    sku = Column(ForeignKey('variants.sku'), primary_key=True)
    on_hand = Column(Integer, default=0, nullable=False)
    reserved = Column(Integer, default=0, nullable=False)
    damaged = Column(Integer, default=0, nullable=False)
    __table_args__ = (CheckConstraint('on_hand >= 0 AND reserved >= 0 AND reserved <= on_hand AND damaged >= 0'),)


class StockMovement(Identity, Base):
    __tablename__ = 'stock_movements'
    sku = Column(ForeignKey('variants.sku'), nullable=False)
    quantity = Column(Integer, nullable=False)
    damaged_quantity = Column(Integer, default=0, nullable=False)
    reference = Column(String(200), nullable=False)
    reason = Column(String(200), nullable=False)
    actor_id = Column(ForeignKey('users.id'))
    __table_args__ = (UniqueConstraint('sku', 'reference'),)


class CartLine(Identity, Base):
    __tablename__ = 'cart_lines'
    user_id = Column(ForeignKey('users.id'), nullable=False, index=True)
    sku = Column(ForeignKey('variants.sku'), nullable=False)
    quantity = Column(Integer, nullable=False)
    __table_args__ = (UniqueConstraint('user_id', 'sku'), CheckConstraint('quantity > 0'))


class Order(Identity, Base):
    __tablename__ = 'orders'
    user_id = Column(ForeignKey('users.id'), nullable=False, index=True)
    request_key = Column(String(100), nullable=False)
    fingerprint = Column(String(64), nullable=False)
    status = Column(String(30), default='PendingPayment', nullable=False, index=True)
    address = Column(JSON, nullable=False)
    total = Column(Integer, nullable=False)
    shipping = Column(Integer, nullable=False)
    currency = Column(String(3), default='VND', nullable=False)
    expires_at = Column(Integer, nullable=False)
    delivered_at = Column(Integer)
    version = Column(Integer, default=1, nullable=False)
    __table_args__ = (UniqueConstraint('user_id', 'request_key'), CheckConstraint('total >= 0 AND shipping >= 0'))


class OrderLine(Identity, Base):
    __tablename__ = 'order_lines'
    order_id = Column(ForeignKey('orders.id'), nullable=False, index=True)
    sku = Column(ForeignKey('variants.sku'), nullable=False)
    snapshot = Column(JSON, nullable=False)
    quantity = Column(Integer, nullable=False)
    unit_price = Column(Integer, nullable=False)
    discount = Column(Integer, default=0, nullable=False)
    __table_args__ = (UniqueConstraint('order_id', 'sku'), CheckConstraint('quantity > 0 AND unit_price >= 0 AND discount >= 0 AND discount <= quantity * unit_price'))


class Reservation(Identity, Base):
    __tablename__ = 'reservations'
    order_id = Column(ForeignKey('orders.id'), nullable=False, index=True)
    sku = Column(ForeignKey('variants.sku'), nullable=False)
    quantity = Column(Integer, nullable=False)
    kind = Column(String(20), default='purchase', nullable=False)
    operation = Column(String(100), nullable=False)
    status = Column(String(20), default='Active', nullable=False)
    __table_args__ = (UniqueConstraint('operation', 'sku'), CheckConstraint('quantity > 0'))


class Payment(Identity, Base):
    __tablename__ = 'payments'
    order_id = Column(ForeignKey('orders.id'), nullable=False, index=True)
    provider_ref = Column(String(160), unique=True, nullable=True)
    operation_key = Column(String(160), unique=True, nullable=False)
    status = Column(String(30), default='Pending', nullable=False)
    amount = Column(Integer, nullable=False)
    currency = Column(String(3), default='VND', nullable=False)
    hosted_url = Column(Text)
    captured_at = Column(Integer)
    error = Column(Text)


class Shipment(Identity, Base):
    __tablename__ = 'shipments'
    order_id = Column(ForeignKey('orders.id'), unique=True, nullable=False)
    tracking_ref = Column(String(160), unique=True, nullable=False)
    status = Column(String(30), default='Registered', nullable=False)


class TrackingEvent(Identity, Base):
    __tablename__ = 'tracking_events'
    shipment_id = Column(ForeignKey('shipments.id'), nullable=False)
    event_id = Column(String(160), unique=True, nullable=False)
    status = Column(String(30), nullable=False)
    occurred_at = Column(Integer, nullable=False)


class ReturnRequest(Identity, Base):
    __tablename__ = 'return_requests'
    order_id = Column(ForeignKey('orders.id'), nullable=False, index=True)
    request_key = Column(String(100), nullable=False)
    status = Column(String(30), default='Requested', nullable=False)
    reason = Column(Text, nullable=False)
    decision = Column(Text)
    remedy = Column(String(20), nullable=False)
    __table_args__ = (UniqueConstraint('order_id', 'request_key'),)


class ReturnLine(Identity, Base):
    __tablename__ = 'return_lines'
    request_id = Column(ForeignKey('return_requests.id'), nullable=False, index=True)
    order_line_id = Column(ForeignKey('order_lines.id'), nullable=False)
    quantity = Column(Integer, nullable=False)
    received = Column(Integer, default=0, nullable=False)
    accepted = Column(Integer, default=0, nullable=False)
    saleable = Column(Integer, default=0, nullable=False)
    replacement_sku = Column(ForeignKey('variants.sku'))
    ordinals = Column(JSON, nullable=False)
    __table_args__ = (UniqueConstraint('request_id', 'order_line_id'), CheckConstraint('quantity > 0 AND saleable >= 0 AND saleable <= accepted AND accepted <= received AND received <= quantity'))


class Inspection(Identity, Base):
    __tablename__ = 'inspections'
    return_line_id = Column(ForeignKey('return_lines.id'), nullable=False)
    receipt_ref = Column(String(160), nullable=False)
    received = Column(Integer, nullable=False)
    accepted = Column(Integer, nullable=False)
    saleable = Column(Integer, nullable=False)
    __table_args__ = (UniqueConstraint('return_line_id', 'receipt_ref'),)


class Exchange(Identity, Base):
    __tablename__ = 'exchanges'
    return_line_id = Column(ForeignKey('return_lines.id'), unique=True, nullable=False)
    sku = Column(ForeignKey('variants.sku'), nullable=False)
    quantity = Column(Integer, nullable=False)
    status = Column(String(30), default='Allocated', nullable=False)
    tracking_ref = Column(String(160), unique=True)


class Refund(Identity, Base):
    __tablename__ = 'refunds'
    payment_id = Column(ForeignKey('payments.id'), nullable=False, index=True)
    request_id = Column(ForeignKey('return_requests.id'))
    operation_key = Column(String(160), unique=True, nullable=False)
    provider_ref = Column(String(160), unique=True)
    amount = Column(Integer, nullable=False)
    status = Column(String(30), default='Requested', nullable=False)
    reason = Column(Text, nullable=False)
    completed_at = Column(Integer)
    error = Column(Text)
    __table_args__ = (CheckConstraint('amount > 0'),)


class RefundAllocation(Identity, Base):
    __tablename__ = 'refund_allocations'
    refund_id = Column(ForeignKey('refunds.id'), nullable=False)
    order_line_id = Column(ForeignKey('order_lines.id'), nullable=False)
    ordinal = Column(Integer, nullable=False)
    amount = Column(Integer, nullable=False)
    __table_args__ = (UniqueConstraint('order_line_id', 'ordinal'), CheckConstraint('amount >= 0'))


class InboxEvent(Identity, Base):
    __tablename__ = 'inbox_events'
    provider = Column(String(30), nullable=False)
    event_id = Column(String(160), nullable=False)
    payload = Column(JSON, nullable=False)
    status = Column(String(20), default='Pending', nullable=False)
    attempts = Column(Integer, default=0, nullable=False)
    error = Column(Text)
    next_retry = Column(Integer, default=0, nullable=False)
    __table_args__ = (UniqueConstraint('provider', 'event_id'),)


class Outbox(Identity, Base):
    __tablename__ = 'outbox_commands'
    operation_key = Column(String(180), unique=True, nullable=False)
    kind = Column(String(30), nullable=False)
    payload = Column(JSON, nullable=False)
    status = Column(String(20), default='Pending', nullable=False)
    attempts = Column(Integer, default=0, nullable=False)
    next_retry = Column(Integer, default=0, nullable=False)
    error = Column(Text)


class Notification(Identity, Base):
    __tablename__ = 'notifications'
    user_id = Column(ForeignKey('users.id'), nullable=False, index=True)
    operation_key = Column(String(180), unique=True, nullable=False)
    message = Column(Text, nullable=False)
    read = Column(Boolean, default=False, nullable=False)


class Review(Identity, Base):
    __tablename__ = 'reviews'
    user_id = Column(ForeignKey('users.id'), nullable=False)
    order_id = Column(ForeignKey('orders.id'), nullable=False)
    product_id = Column(ForeignKey('products.id'), nullable=False)
    rating = Column(Integer, nullable=False)
    text = Column(Text, nullable=False)
    published = Column(Boolean, default=False, nullable=False)
    __table_args__ = (UniqueConstraint('user_id', 'order_id', 'product_id'), CheckConstraint('rating >= 1 AND rating <= 5'))


class AuditEvent(Identity, Base):
    __tablename__ = 'audit_events'
    actor_id = Column(ForeignKey('users.id'))
    action = Column(String(100), nullable=False)
    reference = Column(String(180), nullable=False)
    detail = Column(JSON, nullable=False, default=dict)


class PolicyDocument(Identity, Base):
    __tablename__ = 'policy_documents'
    title = Column(String(160), nullable=False)
    content = Column(Text, nullable=False)
    version = Column(Integer, default=1, nullable=False)
    approved = Column(Boolean, default=False, nullable=False)


class SearchIndex(Identity, Base):
    __tablename__ = 'search_indexes'
    corpus_hash = Column(String(64), unique=True, nullable=False)
    model = Column(String(160), nullable=False)
    product_ids = Column(JSON, nullable=False)
    status = Column(String(30), default='Ready', nullable=False)


class AIFeedback(Identity, Base):
    __tablename__ = 'ai_feedback'
    user_id = Column(ForeignKey('users.id'))
    feature = Column(String(30), nullable=False)
    helpful = Column(Boolean, nullable=False)
    index_id = Column(ForeignKey('search_indexes.id'))
