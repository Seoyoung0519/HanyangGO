from fastapi import APIRouter
from pydantic import BaseModel

from auth.kakao_service import kakao_login

router = APIRouter(
    prefix="/api/auth",
    tags=["Auth"]
)


class KakaoLoginRequest(BaseModel):
    code: str


@router.post("/kakao")
def login_with_kakao(request: KakaoLoginRequest):
    return kakao_login(request.code)