"""Seed de desenvolvimento: cria o usuário admin se não existir.

Uso: docker compose exec backend python -m app.database.seed
"""
import os

from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models.user import User, UserTipo


def seed_admin() -> None:
    email = os.environ.get("ADMIN_EMAIL", "admin@malta.store")
    senha = os.environ.get("ADMIN_SENHA", "admin12345")
    with SessionLocal() as db:
        if db.query(User).filter(User.email == email).first():
            print(f"Admin {email} já existe — nada a fazer.")
            return
        db.add(User(nome="Administrador", email=email, senha_hash=hash_password(senha), tipo=UserTipo.ADMIN))
        db.commit()
        print(f"Admin criado: {email}")


if __name__ == "__main__":
    seed_admin()
