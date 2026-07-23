from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    generate_refresh_token,
    hash_password,
    hash_refresh_token,
    verify_password,
)
from app.models.refresh_token import RefreshToken
from app.models.user import User, UserTipo
from app.repositories.refresh_token_repository import RefreshTokenRepository
from app.repositories.user_repository import UserRepository


class AuthError(Exception):
    """Erro de autenticação com mensagem segura para o cliente."""

    def __init__(self, message: str, status_code: int = 401):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class AuthService:
    def __init__(self, db: Session):
        self.users = UserRepository(db)
        self.tokens = RefreshTokenRepository(db)

    def register(self, nome: str, email: str, senha: str, telefone: str | None) -> tuple[User, str, str]:
        if self.users.get_by_email(email):
            raise AuthError("E-mail já cadastrado", status_code=409)
        user = User(
            nome=nome,
            email=email,
            senha_hash=hash_password(senha),
            telefone=telefone,
            tipo=UserTipo.CLIENTE,
        )
        self.users.add(user)
        return (user, *self._issue_tokens(user))

    def login(self, email: str, senha: str) -> tuple[User, str, str]:
        user = self.users.get_by_email(email)
        if not user or not verify_password(senha, user.senha_hash):
            raise AuthError("E-mail ou senha inválidos")
        if not user.ativo:
            raise AuthError("Conta desativada", status_code=403)
        return (user, *self._issue_tokens(user))

    def refresh(self, raw_refresh_token: str) -> tuple[User, str, str]:
        stored = self.tokens.get_by_hash(hash_refresh_token(raw_refresh_token))
        if not stored or stored.revoked or self._expired(stored):
            raise AuthError("Sessão expirada, faça login novamente")
        user = self.users.get_by_id(stored.user_id)
        if not user or not user.ativo:
            raise AuthError("Sessão expirada, faça login novamente")
        # rotação: o token usado é revogado e um novo é emitido
        self.tokens.revoke(stored)
        return (user, *self._issue_tokens(user))

    def logout(self, raw_refresh_token: str) -> None:
        stored = self.tokens.get_by_hash(hash_refresh_token(raw_refresh_token))
        if stored and not stored.revoked:
            self.tokens.revoke(stored)

    def _issue_tokens(self, user: User) -> tuple[str, str]:
        access = create_access_token(user.id, user.tipo.value)
        raw, token_hash, expires_at = generate_refresh_token()
        self.tokens.add(RefreshToken(user_id=user.id, token_hash=token_hash, expires_at=expires_at))
        return access, raw

    @staticmethod
    def _expired(token: RefreshToken) -> bool:
        expires_at = token.expires_at
        if expires_at.tzinfo is None:
            expires_at = expires_at.replace(tzinfo=timezone.utc)
        return expires_at < datetime.now(timezone.utc)
