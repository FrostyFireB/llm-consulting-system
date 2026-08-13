from fastapi import APIRouter, Depends

from app.api.deps import get_auth_uc, get_current_user_id
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from app.schemas.user import UserPublic
from app.usecases.auth import AuthUseCase

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserPublic, status_code=201)
async def register(
    data: RegisterRequest,
    auth_uc: AuthUseCase = Depends(get_auth_uc),
) -> UserPublic:
    user = await auth_uc.register(data)
    return UserPublic.model_validate(user)


@router.post("/login", response_model=TokenResponse)
async def login(
    data: LoginRequest,
    auth_uc: AuthUseCase = Depends(get_auth_uc),
) -> TokenResponse:
    return await auth_uc.login(data)


@router.get("/me", response_model=UserPublic)
async def me(
    user_id: int = Depends(get_current_user_id),
    auth_uc: AuthUseCase = Depends(get_auth_uc),
) -> UserPublic:
    user = await auth_uc.me(user_id)
    return UserPublic.model_validate(user)