from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.core.security import hash_password, verify_password
from app.models.catalog import Product
from app.models.customer import Address, CashbackEntry, Coupon, Favorite
from app.models.user import User
from app.schemas.customer import AddressIn, PasswordChange, ProfileUpdate


class CustomerError(Exception):
    def __init__(self, message: str, status_code: int = 400):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class CustomerService:
    def __init__(self, db: Session):
        self.db = db

    # ---------- perfil ----------

    def update_profile(self, user: User, data: ProfileUpdate) -> User:
        user.nome = data.nome
        user.telefone = data.telefone
        self.db.commit()
        self.db.refresh(user)
        return user

    def change_password(self, user: User, data: PasswordChange) -> None:
        if not verify_password(data.senha_atual, user.senha_hash):
            raise CustomerError("Senha atual incorreta")
        user.senha_hash = hash_password(data.senha_nova)
        self.db.commit()

    # ---------- endereços ----------

    def list_addresses(self, user: User) -> list[Address]:
        return list(
            self.db.scalars(
                select(Address)
                .where(Address.user_id == user.id)
                .order_by(Address.padrao.desc(), Address.id)
            )
        )

    def create_address(self, user: User, data: AddressIn) -> Address:
        address = Address(user_id=user.id, **data.model_dump())
        if data.padrao:
            self._unset_default(user)
        elif not self.list_addresses(user):
            address.padrao = True  # primeiro endereço vira padrão
        self.db.add(address)
        self.db.commit()
        self.db.refresh(address)
        return address

    def update_address(self, user: User, address_id: int, data: AddressIn) -> Address:
        address = self._own_address(user, address_id)
        if data.padrao and not address.padrao:
            self._unset_default(user)
        for key, value in data.model_dump().items():
            setattr(address, key, value)
        self.db.commit()
        self.db.refresh(address)
        return address

    def delete_address(self, user: User, address_id: int) -> None:
        address = self._own_address(user, address_id)
        self.db.delete(address)
        self.db.commit()

    def _own_address(self, user: User, address_id: int) -> Address:
        address = self.db.get(Address, address_id)
        if not address or address.user_id != user.id:
            raise CustomerError("Endereço não encontrado", status_code=404)
        return address

    def _unset_default(self, user: User) -> None:
        for addr in self.list_addresses(user):
            addr.padrao = False

    # ---------- favoritos ----------

    def list_favorites(self, user: User) -> list[Favorite]:
        return list(
            self.db.scalars(
                select(Favorite)
                .options(
                    selectinload(Favorite.produto).selectinload(Product.variantes),
                    selectinload(Favorite.produto).selectinload(Product.imagens),
                    selectinload(Favorite.produto).selectinload(Product.categoria),
                    selectinload(Favorite.produto).selectinload(Product.marca),
                )
                .where(Favorite.user_id == user.id)
                .order_by(Favorite.created_at.desc())
            )
        )

    def toggle_favorite(self, user: User, produto_id: int) -> bool:
        """Retorna True se favoritou, False se desfavoritou."""
        existing = self.db.scalar(
            select(Favorite).where(Favorite.user_id == user.id, Favorite.produto_id == produto_id)
        )
        if existing:
            self.db.delete(existing)
            self.db.commit()
            return False
        if not self.db.get(Product, produto_id):
            raise CustomerError("Produto não encontrado", status_code=404)
        self.db.add(Favorite(user_id=user.id, produto_id=produto_id))
        self.db.commit()
        return True

    def favorite_ids(self, user: User) -> list[int]:
        return list(
            self.db.scalars(select(Favorite.produto_id).where(Favorite.user_id == user.id))
        )

    # ---------- cashback ----------

    def cashback_balance(self, user: User) -> int:
        return (
            self.db.scalar(
                select(func.coalesce(func.sum(CashbackEntry.valor_centavos), 0)).where(
                    CashbackEntry.user_id == user.id
                )
            )
            or 0
        )

    def cashback_entries(self, user: User) -> list[CashbackEntry]:
        return list(
            self.db.scalars(
                select(CashbackEntry)
                .where(CashbackEntry.user_id == user.id)
                .order_by(CashbackEntry.created_at.desc(), CashbackEntry.id.desc())
            )
        )

    def estornar_cashback(self, user_id: int, valor_centavos: int, descricao: str) -> CashbackEntry:
        """Reverte cashback concedido (cancelamento/devolução). Permite saldo
        negativo — representa cashback já concedido que precisa ser retirado."""
        entry = CashbackEntry(user_id=user_id, valor_centavos=-abs(valor_centavos), descricao=descricao)
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry

    def add_cashback(self, user_id: int, valor_centavos: int, descricao: str) -> CashbackEntry:
        if not self.db.get(User, user_id):
            raise CustomerError("Usuário não encontrado", status_code=404)
        if valor_centavos < 0:
            saldo = (
                self.db.scalar(
                    select(func.coalesce(func.sum(CashbackEntry.valor_centavos), 0)).where(
                        CashbackEntry.user_id == user_id
                    )
                )
                or 0
            )
            if saldo + valor_centavos < 0:
                raise CustomerError("Saldo de cashback insuficiente")
        entry = CashbackEntry(user_id=user_id, valor_centavos=valor_centavos, descricao=descricao)
        self.db.add(entry)
        self.db.commit()
        self.db.refresh(entry)
        return entry


class CouponService:
    def __init__(self, db: Session):
        self.db = db

    def get_by_code(self, codigo: str) -> Coupon | None:
        return self.db.scalar(select(Coupon).where(Coupon.codigo == codigo.upper()))

    def validate(self, codigo: str) -> tuple[Coupon | None, str | None]:
        """Retorna (cupom, motivo_invalido). Cupom válido -> motivo None."""
        coupon = self.get_by_code(codigo)
        if not coupon:
            return None, "Cupom não encontrado"
        if not coupon.vigente():
            return coupon, "Cupom expirado ou esgotado"
        return coupon, None

    def create(self, data) -> Coupon:
        if self.get_by_code(data.codigo):
            raise CustomerError("Código já em uso", status_code=409)
        coupon = Coupon(**data.model_dump())
        self.db.add(coupon)
        self.db.commit()
        self.db.refresh(coupon)
        return coupon

    def list_all(self) -> list[Coupon]:
        return list(self.db.scalars(select(Coupon).order_by(Coupon.id)))

    def update(self, coupon_id: int, data) -> Coupon:
        coupon = self.db.get(Coupon, coupon_id)
        if not coupon:
            raise CustomerError("Cupom não encontrado", status_code=404)
        existing = self.get_by_code(data.codigo)
        if existing and existing.id != coupon_id:
            raise CustomerError("Código já em uso", status_code=409)
        for key, value in data.model_dump().items():
            setattr(coupon, key, value)
        self.db.commit()
        self.db.refresh(coupon)
        return coupon

    def delete(self, coupon_id: int) -> None:
        coupon = self.db.get(Coupon, coupon_id)
        if not coupon:
            raise CustomerError("Cupom não encontrado", status_code=404)
        self.db.delete(coupon)
        self.db.commit()
