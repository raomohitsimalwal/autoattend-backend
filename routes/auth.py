from fastapi import APIRouter, HTTPException, status, Depends
from models.schemas import LoginRequest
from utils.auth_utils import verify_password, create_token, get_current_user
from database import get_db

router = APIRouter()


@router.post("/login")
async def login(body: LoginRequest):
    db = get_db()
    if db is None:
        raise HTTPException(status_code=503, detail="Database unavailable. Check MONGODB_URL in Secrets.")
    user = await db.users.find_one({"username": body.username})
    if not user or not verify_password(body.password, user["password"]):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid username or password")
    token = create_token({"sub": user["username"], "role": user.get("role", "admin")})
    return {
        "access_token": token,
        "token_type": "bearer",
        "user": {
            "username": user["username"],
            "name": user.get("name", user["username"]),
            "role": user.get("role", "admin"),
        },
    }


@router.get("/me")
async def me(current_user: dict = Depends(get_current_user)):
    return {
        "username": current_user["username"],
        "name": current_user.get("name", current_user["username"]),
        "role": current_user.get("role", "admin"),
    }
