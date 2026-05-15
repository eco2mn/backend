from fastapi import APIRouter, HTTPException, status
from datetime import timedelta
from models.schemas import UserLogin, Token, UserCreate, UserResponse
from utils.auth import authenticate_user, create_access_token, get_password_hash
from config.settings import settings
from config.database import execute_query

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.post("/login", response_model=Token)
async def login(user_data: UserLogin):
    """Хэрэглэгч нэвтрэх"""
    user = authenticate_user(user_data.username, user_data.password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Хэрэглэгчийн нэр эсвэл нууц үг буруу",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user['username'], "user_id": user['id']},
        expires_delta=access_token_expires
    )
    
    return {"access_token": access_token, "token_type": "bearer"}

@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def register(user_data: UserCreate):
    """Шинэ хэрэглэгч бүртгэх"""
    # Хэрэглэгч байгаа эсэхийг шалгах
    existing_user = execute_query(
        "SELECT id FROM users WHERE username = %s OR email = %s",
        (user_data.username, user_data.email),
        fetch_one=True
    )
    
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Хэрэглэгчийн нэр эсвэл имэйл аль хэдийн бүртгэгдсэн байна"
        )
    
    # Нууц үг hash хийх
    hashed_password = get_password_hash(user_data.password)
    
    # Хэрэглэгч үүсгэх
    query = """
        INSERT INTO users (username, email, hashed_password, full_name, is_active, is_admin)
        VALUES (%s, %s, %s, %s, TRUE, FALSE)
    """
    user_id = execute_query(
        query,
        (user_data.username, user_data.email, hashed_password, user_data.full_name)
    )
    
    # Үүссэн хэрэглэгчийг буцаах
    new_user = execute_query(
        "SELECT id, username, email, full_name, is_active, is_admin, created_at FROM users WHERE id = %s",
        (user_id,),
        fetch_one=True
    )
    
    return new_user
