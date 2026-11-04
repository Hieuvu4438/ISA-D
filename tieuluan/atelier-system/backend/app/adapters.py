"""External services are opt-in. No credentials are required by the mock providers."""
import hashlib
import hmac
import json
import smtplib
from email.message import EmailMessage
import httpx
from .config import settings


def check_hmac(raw, signature, secret):
    return bool(secret) and hmac.compare_digest(hmac.new(secret.encode(), raw, hashlib.sha256).hexdigest(), signature)


class MockPayment:
    name = 'mock'

    def create(self, payment, order):
        return {'provider_ref': f'mock_{payment.id}', 'hosted_url': f'/orders/{order.id}'}

    def refund(self, refund, payment):
        return {'provider_ref': f'mock_refund_{refund.id}', 'status': 'Succeeded'}

    def cancel(self, payment):
        return None

    def reconcile(self, payment):
        # A mock capture exists only after an explicit customer action.
        return None


class StripePayment:
    name = 'stripe'

    def request(self, method, path, *, data=None, key=None):
        if not settings.stripe_secret_key:
            raise RuntimeError('STRIPE_SECRET_KEY is not configured')
        headers = {'Idempotency-Key': key} if key else {}
        with httpx.Client(timeout=20) as client:
            response = client.request(method, f'https://api.stripe.com/v1/{path}', data=data,
                                      auth=(settings.stripe_secret_key, ''), headers=headers)
            response.raise_for_status()
            return response.json()

    def create(self, payment, order):
        result = self.request('POST', 'checkout/sessions', key=payment.operation_key, data={
            'mode': 'payment', 'client_reference_id': order.id, 'metadata[payment_id]': payment.id,
            'success_url': f'{settings.frontend_url}/orders/{order.id}?payment=returned',
            'cancel_url': f'{settings.frontend_url}/orders/{order.id}?payment=cancelled',
            'line_items[0][price_data][currency]': 'vnd',
            'line_items[0][price_data][unit_amount]': str(order.total),
            'line_items[0][price_data][product_data][name]': f'Atelier Fashion #{order.id[:8]}',
            'line_items[0][quantity]': '1',
        })
        return {'provider_ref': result['id'], 'hosted_url': result['url']}

    def refund(self, refund, payment):
        session = self.request('GET', f'checkout/sessions/{payment.provider_ref}')
        result = self.request('POST', 'refunds', key=refund.operation_key,
                              data={'payment_intent': session['payment_intent'], 'amount': str(refund.amount),
                                    'metadata[local_refund_id]': refund.id})
        return {'provider_ref': result['id'], 'status': 'Succeeded' if result['status'] == 'succeeded' else 'Pending'}

    def cancel(self, payment):
        if not payment.provider_ref:
            return
        session = self.request('GET', f'checkout/sessions/{payment.provider_ref}')
        if session['status'] == 'open':
            self.request('POST', f'checkout/sessions/{payment.provider_ref}/expire', key=f'expire:{payment.id}')

    def reconcile(self, payment):
        if not payment.provider_ref:
            return None
        obj = self.request('GET', f'checkout/sessions/{payment.provider_ref}')
        if obj.get('payment_status') == 'paid':
            return {'provider_ref': obj['id'], 'payment_id': payment.id, 'status': 'Succeeded',
                    'amount': obj['amount_total'], 'currency': obj['currency'].upper()}
        return None


def payment_adapter():
    if settings.payment_provider == 'stripe':
        return StripePayment()
    if settings.payment_provider != 'mock' or settings.production:
        raise RuntimeError('Configure a real payment provider in production')
    return MockPayment()


def verify_stripe(raw, signature):
    import time
    parts = {}
    for pair in signature.split(','):
        if '=' in pair:
            key, value = pair.split('=', 1)
            parts.setdefault(key, []).append(value)
    timestamp = int(parts.get('t', ['0'])[0])
    if not settings.stripe_webhook_secret or abs(time.time()-timestamp) > 300:
        raise ValueError('Webhook timestamp/secret invalid')
    expected = hmac.new(settings.stripe_webhook_secret.encode(), str(timestamp).encode()+b'.'+raw, hashlib.sha256).hexdigest()
    if not any(hmac.compare_digest(expected, value) for value in parts.get('v1', [])):
        raise ValueError('Webhook signature invalid')
    return json.loads(raw)


def register_shipment(order, lines, operation_key):
    if settings.carrier_url:
        if not settings.carrier_key:
            raise RuntimeError('CARRIER_API_KEY is not configured')
        with httpx.Client(timeout=20) as client:
            response = client.post(settings.carrier_url.rstrip('/')+'/shipments',
                                   headers={'Authorization': f'Bearer {settings.carrier_key}', 'Idempotency-Key': operation_key},
                                   json={'reference': operation_key, 'recipient': order.address, 'lines': lines})
            response.raise_for_status()
            return response.json()['tracking_ref']
    if settings.production:
        raise RuntimeError('Configure a carrier API in production')
    return f'AT-{hashlib.sha256(operation_key.encode()).hexdigest()[:12].upper()}'


def email_notice(email, message):
    if not settings.smtp_host:
        # Notification still exists in the application's inbox.
        return
    mail = EmailMessage()
    mail['From'], mail['To'], mail['Subject'] = settings.smtp_from, email, 'Atelier Fashion — Cập nhật đơn hàng'
    mail.set_content(message)
    with smtplib.SMTP(settings.smtp_host, 587, timeout=15) as smtp:
        smtp.starttls()
        if settings.smtp_user:
            smtp.login(settings.smtp_user, settings.smtp_password)
        smtp.send_message(mail)
