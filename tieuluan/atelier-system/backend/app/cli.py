"""Operator bootstrap: passwords come from a hidden prompt, never shell arguments."""
import argparse
import getpass
from sqlalchemy import select, delete
from .db import SessionLocal
from .models import User, SessionToken
from .security import password_hash
from .services import audit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('command', choices=['create-admin', 'reset-mfa'])
    parser.add_argument('email')
    args = parser.parse_args()
    with SessionLocal.begin() as db:
        user = db.scalar(select(User).where(User.email == args.email.lower()).with_for_update())
        if args.command == 'create-admin':
            if user:
                raise SystemExit('Account already exists; use an authorised administrator to change roles.')
            password = getpass.getpass('New admin password (10+ characters): ')
            if len(password) < 10 or password != getpass.getpass('Repeat password: '):
                raise SystemExit('Invalid password or mismatch')
            user = User(email=args.email.lower(), name='Administrator', roles=['admin'], password_hash=password_hash(password))
            db.add(user); db.flush()
            audit(db, None, 'operator.admin_bootstrap', user.id)
        else:
            if not user:
                raise SystemExit('Account not found')
            if input('Confirm operator identity was verified (type RESET): ') != 'RESET':
                raise SystemExit('Cancelled')
            user.totp_secret = user.pending_totp_secret = user.last_totp_counter = None
            db.execute(delete(SessionToken).where(SessionToken.user_id == user.id))
            audit(db, None, 'operator.mfa_reset', user.id)
    print('Done. Staff must enrol MFA before operational access in production.')


if __name__ == '__main__':
    main()
