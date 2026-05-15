from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from models.schemas import (
    LocationCreate, LocationResponse,
    SolarSystemCreate, SolarSystemResponse,
    InverterCreate, InverterResponse,
    PowerDataCreate, PowerDataResponse
)
from utils.auth import get_current_user, get_current_admin_user
from config.database import execute_query

router = APIRouter(prefix="/power", tags=["Power Management"])

# Location endpoints
@router.post("/locations", response_model=LocationResponse, status_code=status.HTTP_201_CREATED)
async def create_location(location: LocationCreate, current_user: dict = Depends(get_current_admin_user)):
    """Шинэ байршил үүсгэх (Админ эрх шаардлагатай)"""
    query = """
        INSERT INTO locations (name, address, latitude, longitude, description)
        VALUES (%s, %s, %s, %s, %s)
    """
    location_id = execute_query(
        query,
        (location.name, location.address, location.latitude, location.longitude, location.description)
    )
    
    new_location = execute_query(
        "SELECT * FROM locations WHERE id = %s",
        (location_id,),
        fetch_one=True
    )
    return new_location

@router.get("/locations", response_model=List[LocationResponse])
async def get_locations(current_user: dict = Depends(get_current_user)):
    """Бүх байршлуудыг авах"""
    locations = execute_query("SELECT * FROM locations ORDER BY created_at DESC", fetch_all=True)
    return locations

@router.get("/locations/{location_id}", response_model=LocationResponse)
async def get_location(location_id: int, current_user: dict = Depends(get_current_user)):
    """Тодорхой байршлын мэдээлэл авах"""
    location = execute_query(
        "SELECT * FROM locations WHERE id = %s",
        (location_id,),
        fetch_one=True
    )
    if not location:
        raise HTTPException(status_code=404, detail="Байршил олдсонгүй")
    return location

# Solar System endpoints
@router.post("/solar-systems", response_model=SolarSystemResponse, status_code=status.HTTP_201_CREATED)
async def create_solar_system(system: SolarSystemCreate, current_user: dict = Depends(get_current_admin_user)):
    """Нарны систем үүсгэх"""
    query = """
        INSERT INTO solar_systems (location_id, system_name, capacity_kw, installation_date, status)
        VALUES (%s, %s, %s, %s, %s)
    """
    system_id = execute_query(
        query,
        (system.location_id, system.system_name, system.capacity_kw, 
         system.installation_date, system.status)
    )
    
    new_system = execute_query(
        "SELECT * FROM solar_systems WHERE id = %s",
        (system_id,),
        fetch_one=True
    )
    return new_system

@router.get("/solar-systems", response_model=List[SolarSystemResponse])
async def get_solar_systems(location_id: int = None, current_user: dict = Depends(get_current_user)):
    """Нарны системүүдийг авах"""
    if location_id:
        query = "SELECT * FROM solar_systems WHERE location_id = %s ORDER BY created_at DESC"
        systems = execute_query(query, (location_id,), fetch_all=True)
    else:
        query = "SELECT * FROM solar_systems ORDER BY created_at DESC"
        systems = execute_query(query, fetch_all=True)
    return systems

# Inverter endpoints
@router.post("/inverters", response_model=InverterResponse, status_code=status.HTTP_201_CREATED)
async def create_inverter(inverter: InverterCreate, current_user: dict = Depends(get_current_admin_user)):
    """Инвертер үүсгэх"""
    query = """
        INSERT INTO inverters (solar_system_id, inverter_name, model, capacity_kw, serial_number, status)
        VALUES (%s, %s, %s, %s, %s, %s)
    """
    inverter_id = execute_query(
        query,
        (inverter.solar_system_id, inverter.inverter_name, inverter.model,
         inverter.capacity_kw, inverter.serial_number, inverter.status)
    )
    
    new_inverter = execute_query(
        "SELECT * FROM inverters WHERE id = %s",
        (inverter_id,),
        fetch_one=True
    )
    return new_inverter

@router.get("/inverters", response_model=List[InverterResponse])
async def get_inverters(solar_system_id: int = None, current_user: dict = Depends(get_current_user)):
    """Инвертерүүдийг авах"""
    if solar_system_id:
        query = "SELECT * FROM inverters WHERE solar_system_id = %s ORDER BY created_at DESC"
        inverters = execute_query(query, (solar_system_id,), fetch_all=True)
    else:
        query = "SELECT * FROM inverters ORDER BY created_at DESC"
        inverters = execute_query(query, fetch_all=True)
    return inverters

# Power Data endpoints
@router.post("/data", response_model=PowerDataResponse, status_code=status.HTTP_201_CREATED)
async def create_power_data(data: PowerDataCreate):
    """Цахилгааны мэдээлэл оруулах (sensor-оос ирнэ)"""
    query = """
        INSERT INTO power_data (location_id, solar_system_id, inverter_id, 
                               solar_production_kw, grid_consumption_kw, 
                               total_consumption_kw, battery_level_percent)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    data_id = execute_query(
        query,
        (data.location_id, data.solar_system_id, data.inverter_id,
         data.solar_production_kw, data.grid_consumption_kw,
         data.total_consumption_kw, data.battery_level_percent)
    )
    
    new_data = execute_query(
        "SELECT * FROM power_data WHERE id = %s",
        (data_id,),
        fetch_one=True
    )
    return new_data

@router.get("/data/{location_id}", response_model=List[PowerDataResponse])
async def get_power_data(
    location_id: int,
    limit: int = 100,
    current_user: dict = Depends(get_current_user)
):
    """Цахилгааны мэдээлэл авах"""
    query = """
        SELECT * FROM power_data 
        WHERE location_id = %s 
        ORDER BY timestamp DESC 
        LIMIT %s
    """
    data = execute_query(query, (location_id, limit), fetch_all=True)
    return data

@router.get("/data/{location_id}/latest", response_model=PowerDataResponse)
async def get_latest_power_data(location_id: int, current_user: dict = Depends(get_current_user)):
    """Хамгийн сүүлийн цахилгааны мэдээлэл авах"""
    query = """
        SELECT * FROM power_data 
        WHERE location_id = %s 
        ORDER BY timestamp DESC 
        LIMIT 1
    """
    data = execute_query(query, (location_id,), fetch_one=True)
    if not data:
        raise HTTPException(status_code=404, detail="Мэдээлэл олдсонгүй")
    return data
