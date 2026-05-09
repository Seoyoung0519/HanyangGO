import requests
from fastapi import HTTPException

from core.config import KAKAO_REST_API_KEY, KAKAO_REDIRECT_URI, KAKAO_CLIENT_SECRET
from database.supabase_client import supabase
from auth.jwt_handler import create_access_token


def get_kakao_token(code: str):
    url = "https://kauth.kakao.com/oauth/token"

    data = {
        "grant_type": "authorization_code",
        "client_id": KAKAO_REST_API_KEY,
        "redirect_uri": KAKAO_REDIRECT_URI,
        "code": code,
    }

    if KAKAO_CLIENT_SECRET:
        data["client_secret"] = KAKAO_CLIENT_SECRET

    headers = {
        "Content-Type": "application/x-www-form-urlencoded;charset=utf-8"
    }

    response = requests.post(url, data=data, headers=headers)

    print("KAKAO TOKEN STATUS:", response.status_code)
    print("KAKAO TOKEN RESPONSE:", response.text)

    if response.status_code != 200:
        raise HTTPException(
            status_code=400,
            detail=f"Kakao token request failed: {response.text}"
        )

    return response.json()


def get_kakao_user_info(access_token: str):
    url = "https://kapi.kakao.com/v2/user/me"

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/x-www-form-urlencoded;charset=utf-8"
    }

    response = requests.get(url, headers=headers)

    if response.status_code != 200:
        raise HTTPException(
            status_code=400,
            detail=f"Kakao user info request failed: {response.text}"
        )

    return response.json()


def find_profile_by_provider(provider: str, provider_user_id: str):
    result = (
        supabase.table("profiles")
        .select("*")
        .eq("provider", provider)
        .eq("provider_user_id", provider_user_id)
        .execute()
    )

    if result.data:
        return result.data[0]

    return None


def create_kakao_profile(kakao_user: dict):
    kakao_id = str(kakao_user.get("id"))

    kakao_account = kakao_user.get("kakao_account", {})
    profile = kakao_account.get("profile", {})

    email = kakao_account.get("email")
    nickname = profile.get("nickname") or "카카오 사용자"

    insert_data = {
        "email": email,
        "nickname": nickname,
        "age": None,
        "login_type": "kakao",
        "provider": "kakao",
        "provider_user_id": kakao_id,
        "level": 1,
        "exp": 0
    }

    result = (
        supabase.table("profiles")
        .insert(insert_data)
        .execute()
    )

    if not result.data:
        raise HTTPException(
            status_code=500,
            detail="Failed to create kakao profile"
        )

    return result.data[0]


def kakao_login(code: str):
    token_data = get_kakao_token(code)
    kakao_access_token = token_data.get("access_token")

    if not kakao_access_token:
        raise HTTPException(
            status_code=400,
            detail="Kakao access token not found"
        )

    kakao_user = get_kakao_user_info(kakao_access_token)

    kakao_id = str(kakao_user.get("id"))

    profile = find_profile_by_provider(
        provider="kakao",
        provider_user_id=kakao_id
    )

    is_new_user = False

    if profile is None:
        profile = create_kakao_profile(kakao_user)
        is_new_user = True

    service_access_token = create_access_token({
        "profile_id": profile["id"],
        "provider": "kakao",
        "email": profile.get("email")
    })

    return {
        "accessToken": service_access_token,
        "tokenType": "bearer",
        "isNewUser": is_new_user,
        "user": {
            "id": profile["id"],
            "email": profile.get("email"),
            "nickname": profile.get("nickname"),
            "loginType": profile.get("login_type"),
            "level": profile.get("level"),
            "exp": profile.get("exp")
        }
    }