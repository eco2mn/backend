from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
import uuid
from models.schemas import UserCreate, UserResponse, LocationCreate, LocationResponse
from utils.auth import get_current_admin_user, get_password_hash
from config.database import execute_query

router = APIRouter(prefix="/admin", tags=["Admin"])

@router.get("/users", response_model=List[UserResponse])
async def get_all_users(current_user: dict = Depends(get_current_admin_user)):
    """Бүх хэрэглэгчдийг авах (Админ эрх шаардлагатай)"""
    users = execute_query(
        "SELECT id, username, email, full_name, is_active, is_admin, created_at FROM users ORDER BY created_at DESC",
        fetch_all=True
    )
    return users

@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(user_data: UserCreate, current_user: dict = Depends(get_current_admin_user)):
    """Шинэ хэрэглэгч үүсгэх (Админ эрх шаардлагатай)"""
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

@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(user_id: int, current_user: dict = Depends(get_current_admin_user)):
    """Хэрэглэгч устгах (Админ эрх шаардлагатай)"""
    # Өөрийгөө устгахыг хориглох
    if user_id == current_user['id']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Өөрийгөө устгах боломжгүй"
        )
    
    # Хэрэглэгч байгаа эсэхийг шалгах
    user = execute_query(
        "SELECT id FROM users WHERE id = %s",
        (user_id,),
        fetch_one=True
    )
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Хэрэглэгч олдсонгүй"
        )
    
    # Устгах
    execute_query("DELETE FROM users WHERE id = %s", (user_id,))
    return None

@router.patch("/users/{user_id}/admin")
async def toggle_admin_status(
    user_id: int,
    data: dict,
    current_user: dict = Depends(get_current_admin_user)
):
    """Хэрэглэгчийн админ эрхийг өөрчлөх"""
    # Өөрийн эрхийг өөрчлөхийг хориглох
    if user_id == current_user['id']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Өөрийн эрхийг өөрчлөх боломжгүй"
        )
    
    is_admin = data.get('is_admin', False)
    
    execute_query(
        "UPDATE users SET is_admin = %s WHERE id = %s",
        (is_admin, user_id)
    )
    
    return {"message": "Эрх амжилттай шинэчлэгдлээ"}


# Location Management
@router.get("/locations", response_model=List[LocationResponse])
async def get_all_locations_admin(current_user: dict = Depends(get_current_admin_user)):
    """Бүх байршлуудыг авах (UUID-тай)"""
    locations = execute_query(
        "SELECT * FROM locations ORDER BY created_at DESC",
        fetch_all=True
    )
    return locations

@router.post("/locations", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
async def create_location_admin(location: LocationCreate, current_user: dict = Depends(get_current_admin_user)):
    """Шинэ байршил үүсгэх (UUID автоматаар үүснэ, бүх sensor төрлүүд автоматаар үүснэ)"""
    location_uuid = str(uuid.uuid4())
    
    # Байршил үүсгэх
    query = """
        INSERT INTO locations (uuid, name, address, latitude, longitude, description)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    location_id = execute_query(
        query,
        (location_uuid, location.name, location.address, location.latitude, 
         location.longitude, location.description)
    )
    
    # Бүх sensor төрлүүдийг авах
    sensor_types = execute_query(
        "SELECT id, type_name, description FROM sensor_types",
        fetch_all=True
    )
    
    # Sensor төрөл бүрээр sensor үүсгэх (бүгд ижил UUID ашиглана)
    for sensor_type in sensor_types:
        sensor_query = """
            INSERT INTO sensors (location_id, sensor_type_id, sensor_name, sensor_id_code, status)
            VALUES (%s, %s, %s, %s, %s)
        """
        sensor_name = f"{location.name} - {sensor_type['description']}"
        execute_query(
            sensor_query,
            (location_id, sensor_type['id'], sensor_name, location_uuid, 'active')
        )
    
    new_location = execute_query(
        "SELECT * FROM locations WHERE id = %s",
        (location_id,),
        fetch_one=True
    )
    
    return new_location

@router.delete("/locations/{location_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_location_admin(location_id: int, current_user: dict = Depends(get_current_admin_user)):
    """Байршил устгах"""
    location = execute_query(
        "SELECT id FROM locations WHERE id = %s",
        (location_id,),
        fetch_one=True
    )
    
    if not location:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Байршил олдсонгүй"
        )
    
    execute_query("DELETE FROM locations WHERE id = %s", (location_id,))
    return None


# Sensor Management
@router.get("/sensor-types")
async def get_sensor_types(current_user: dict = Depends(get_current_admin_user)):
    """Sensor төрлүүдийг авах"""
    types = execute_query(
        "SELECT * FROM sensor_types ORDER BY id",
        fetch_all=True
    )
    return types

@router.get("/sensors")
async def get_all_sensors_admin(current_user: dict = Depends(get_current_admin_user)):
    """Бүх sensor-уудыг авах"""
    sensors = execute_query(
        "SELECT * FROM sensors ORDER BY created_at DESC",
        fetch_all=True
    )
    return sensors

@router.post("/sensors", status_code=status.HTTP_201_CREATED)
async def create_sensor_admin(sensor_data: dict, current_user: dict = Depends(get_current_admin_user)):
    """Шинэ sensor үүсгэх (UUID автоматаар үүснэ)"""
    sensor_uuid = str(uuid.uuid4())
    
    query = """
        INSERT INTO sensors (location_id, sensor_type_id, sensor_name, sensor_id_code, status)
        VALUES (%s, %s, %s, %s, %s)
    """
    sensor_id = execute_query(
        query,
        (sensor_data['location_id'], sensor_data['sensor_type_id'], 
         sensor_data['sensor_name'], sensor_uuid, sensor_data.get('status', 'active'))
    )
    
    new_sensor = execute_query(
        "SELECT * FROM sensors WHERE id = %s",
        (sensor_id,),
        fetch_one=True
    )
    
    return new_sensor

@router.delete("/sensors/{sensor_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_sensor_admin(sensor_id: int, current_user: dict = Depends(get_current_admin_user)):
    """Sensor устгах"""
    sensor = execute_query(
        "SELECT id FROM sensors WHERE id = %s",
        (sensor_id,),
        fetch_one=True
    )
    
    if not sensor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sensor олдсонгүй"
        )
    
    execute_query("DELETE FROM sensors WHERE id = %s", (sensor_id,))
    return None
