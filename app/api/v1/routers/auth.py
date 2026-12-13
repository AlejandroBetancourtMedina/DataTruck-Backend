from fastapi import APIRouter, Depends

from app.core.security import get_current_user


router = APIRouter(
    prefix="/auth",
    tags=["Authentication"]
)


@router.get("/me")
def me(current_user: dict = Depends(get_current_user)):

    return {
        "authenticated": True,
        "user": {
            "id": current_user.get("sub"),
            "username": current_user.get("username")
        }
    }