from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user, require_roles
from app.models.user import User, UserTipo
from app.repositories.user_repository import UserRepository
from app.schemas.auth import LoginRequest, RefreshRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserOut
from app.services.auth_service import AuthError, AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


def _token_response(user: User, access: str, refresh: str) -> TokenResponse:
    return TokenResponse(access_token=access, refresh_token=refresh, user=UserOut.model_validate(user))


@router.post("/register", response_model=TokenResponse, status_code=status.HTTP_201_CREATED)
def register(body: RegisterRequest, db: Session = Depends(get_db)):
    try:
        user, access, refresh = AuthService(db).register(body.nome, body.email, body.senha, body.telefone)
    except AuthError as e:
        raise HTTPException(e.status_code, e.message)
    return _token_response(user, access, refresh)


@router.post("/login", response_model=TokenResponse)
def login(body: LoginRequest, db: Session = Depends(get_db)):
    try:
        user, access, refresh = AuthService(db).login(body.email, body.senha)
    except AuthError as e:
        raise HTTPException(e.status_code, e.message)
    return _token_response(user, access, refresh)


@router.post("/refresh", response_model=TokenResponse)
def refresh(body: RefreshRequest, db: Session = Depends(get_db)):
    try:
        user, access, refresh_token = AuthService(db).refresh(body.refresh_token)
    except AuthError as e:
        raise HTTPException(e.status_code, e.message)
    return _token_response(user, access, refresh_token)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
def logout(body: RefreshRequest, db: Session = Depends(get_db)):
    AuthService(db).logout(body.refresh_token)


@router.get("/me", response_model=UserOut)
def me(user: User = Depends(get_current_user)):
    return user


@router.get(
    "/usuarios",
    response_model=list[UserOut],
    dependencies=[Depends(require_roles(UserTipo.ADMIN))],
)
def list_usuarios(db: Session = Depends(get_db)):
    return UserRepository(db).list_all()
