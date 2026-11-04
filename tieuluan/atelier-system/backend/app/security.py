import base64
import hashlib
import hmac
import secrets
import struct
import time
from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from .db import get_db
from .models import SessionToken, User, now
from .config import settings

ROLES = {'customer', 'merchandiser', 'warehouse', 'service', 'finance', 'manager', 'admin'}


def fail(status, message):
    raise HTTPException(status, message)


def password_hash(password):
    salt = secrets.token_hex(16)
    value = hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1).hex()
    return f'scrypt${salt}${value}'


def verify_password(password, encoded):
    try:
        _, salt, expected = encoded.split('$')
        actual = hashlib.scrypt(password.encode(), salt=salt.encode(), n=16384, r=8, p=1).hex()
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError):
        return False


def totp_counter(secret, code):
    if not code or not code.isdigit() or len(code) != 6:
        return None
    for offset in [-1, 0, 1]:
        counter = int(time.time()) // 30 + offset
        key = base64.b32decode(secret, casefold=True)
        digest = hmac.new(key, struct.pack('>Q', counter), hashlib.sha1).digest()
        start = digest[-1] & 15
        value = (struct.unpack('>I', digest[start:start+4])[0] & 0x7fffffff) % 1000000
        if hmac.compare_digest(f'{value:06}', code):
            return counter
    return None


def new_session(db, user, response, mfa=False):
    token = secrets.token_urlsafe(40)
    session = SessionToken(token_hash=hashlib.sha256(token.encode()).hexdigest(), user_id=user.id,
                           csrf=secrets.token_urlsafe(32), expires_at=now()+86400, mfa_verified=mfa)
    db.add(session)
    response.set_cookie('atelier_session', token, httponly=True, secure=settings.cookie_secure,
                        samesite='lax', max_age=86400, path='/')
    return session


def current_user(request: Request, db=Depends(get_db)):
    token = request.cookies.get('atelier_session', '')
    session = db.scalar(select(SessionToken).where(SessionToken.token_hash == hashlib.sha256(token.encode()).hexdigest()))
    if not session or session.expires_at <= now():
        fail(401, 'Vui lòng đăng nhập để tiếp tục.')
    user = db.get(User, session.user_id)
    if not user or not user.active:
        fail(401, 'Tài khoản đã bị vô hiệu hóa.')
    if request.method not in {'GET', 'HEAD', 'OPTIONS'}:
        supplied = request.headers.get('X-CSRF-Token', '')
        if not hmac.compare_digest(supplied, session.csrf):
            fail(403, 'Phiên xác thực không hợp lệ. Hãy tải lại trang.')
    request.state.session = session
    return user


def require(*roles):
    def dependency(request: Request, user=Depends(current_user)):
        if not set(user.roles) & set(roles):
            fail(403, 'Vai trò của bạn không có quyền thực hiện thao tác này.')
        if settings.production and not request.state.session.mfa_verified:
            fail(403, 'Tài khoản nhân viên cần xác thực hai bước.')
        return user
    return dependency


def public_user(user):
    return {'id': user.id, 'name': user.name, 'email': user.email, 'roles': user.roles,
            'active': user.active, 'mfa_enabled': bool(user.totp_secret)}
