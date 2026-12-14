import getpass
import re
import sys

from backend import create_app
from backend.extensions import db
from backend.modules.users.infrastructure.models import User

PASSWORD_MIN_LENGTH = 12


def validate_bootstrap_credentials(email, password):
    email = email.strip().lower()
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("Inserisci un indirizzo email valido.")
    if len(password) < PASSWORD_MIN_LENGTH:
        raise ValueError(
            f"La password deve contenere almeno {PASSWORD_MIN_LENGTH} caratteri."
        )
    if len({ch for ch in password}) < 8:
        raise ValueError("La password deve contenere almeno 8 caratteri diversi.")
    return email


def bootstrap_admin(email=None, password=None, app=None):
    if app is None:
        app = create_app()

    with app.app_context():
        existing_admin = User.query.filter(
            User.role.in_(("owner", "admin"))
        ).first()
        if existing_admin:
            raise RuntimeError("Esiste gia un amministratore; il bootstrap e disponibile una sola volta.")

        if email is None:
            email = input("Email del primo amministratore: ").strip()
        if password is None:
            password = getpass.getpass("Password del primo amministratore: ")
            confirmation = getpass.getpass("Conferma password: ")
            if password != confirmation:
                raise ValueError("Le password non coincidono.")

        email = validate_bootstrap_credentials(email, password)
        user = User(
            email=email,
            first_name="Admin",
            last_name="User",
            role="owner",
            is_active=True,
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        print(f"Primo amministratore {email} creato con successo.")
        return user

def create_admin(email, password, app=None):
    email = email.lower()
    if app is None:
        app = create_app()
    with app.app_context():
        # Controlla se l'utente esiste già
        user = User.query.filter_by(email=email).first()
        if user:
            print(f"Utente {email} trovato. Aggiornamento permessi a Admin...")
            user.role = "admin"
            user.is_active = True
            db.session.commit()
            return

        user = User(
            email=email,
            first_name="Admin",
            last_name="User",
            role="admin",
            is_active=True
        )
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        print(f"Utente Admin {email} creato con successo!")

if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Uso: python -m backend.create_admin <email> <password>")
    else:
        create_admin(sys.argv[1], sys.argv[2])
